"""Stage 2: 2D HTS REBCO coil magnetics, Lorentz forces, quench protection, and 40 K cryostat."""

from dataclasses import dataclass

import numpy as np

from .constants import MU0, PI, SIGMA_SB, STAGE2_COILS


@dataclass(frozen=True)
class CoilAuditResult:
    name: str
    turns: int
    i_op_a: float
    fill_factor: float
    j_eng_amm2: float
    b_max_t: float
    br_max_t: float
    ic_40k_a: float
    load_fraction: float
    fz_kn: float
    sigma_hoop_mpa: float
    mass_conductor_kg: float
    l_self_h: float
    e_self_mj: float
    passed: bool


@dataclass(frozen=True)
class Stage2Result:
    coils: tuple[CoilAuditResult, ...]
    sum_fz_kn: float
    total_conductor_kg: float
    est_stored_energy_mj: float
    bz_hel_t: float
    bz_choke_t: float
    bz_icrh_t: float
    mirror_ratio: float
    quench_v_gnd_v: float
    quench_tau_s: float
    quench_int_j2_dt: float
    quench_margin: float
    barrel_stress_mpa: float
    barrel_sf: float
    q_load_40k_w: float
    q_load_120k_w: float
    magnet_cryo_mass_kg: float
    passed: bool


def _build_filaments(nr: int = 3, nz: int = 6) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Discretize all four solenoids into current loop filaments."""
    ci_list: list[int] = []
    r_list: list[float] = []
    z_list: list[float] = []
    i_list: list[float] = []

    for ci, coil in enumerate(STAGE2_COILS):
        dr = (coil.r2 - coil.r1) / nr
        dz = coil.length / nz
        i_fil = coil.ni / (nr * nz)
        for ir in range(nr):
            rf = coil.r1 + (ir + 0.5) * dr
            for iz in range(nz):
                zf = (coil.zc - 0.5 * coil.length) + (iz + 0.5) * dz
                ci_list.append(ci)
                r_list.append(rf)
                z_list.append(zf)
                i_list.append(i_fil)

    return (
        np.asarray(ci_list, dtype=np.int64),
        np.asarray(r_list, dtype=np.float64),
        np.asarray(z_list, dtype=np.float64),
        np.asarray(i_list, dtype=np.float64),
    )


def _field_from_filaments(
    r_eval: np.ndarray,
    z_eval: np.ndarray,
    a_fil: np.ndarray,
    z_fil: np.ndarray,
    i_fil: np.ndarray,
    skip_diagonal: bool = False,
    n_phi: int = 24,
) -> tuple[np.ndarray, np.ndarray]:
    """Vectorized Biot-Savart (Br, Bz) evaluation from coaxial filament loops."""
    dphi = PI / n_phi
    cos_phi = np.cos((np.arange(n_phi, dtype=np.float64) + 0.5) * dphi)

    # Shapes: eval (M, 1, 1), fil (1, N, 1), phi (1, 1, K)
    r = r_eval[:, None, None]
    z = z_eval[:, None, None]
    a = a_fil[None, :, None]
    zl = z_fil[None, :, None]
    c = cos_phi[None, None, :]

    dz = z - zl
    r2 = r * r + a * a - 2.0 * r * a * c + dz * dz
    valid = r2 >= 1.0e-8
    r2_safe = np.where(valid, r2, 1.0)
    inv_r3 = np.where(valid, 1.0 / (r2_safe * np.sqrt(r2_safe)), 0.0)

    sum_br = np.sum((a * dz * c) * inv_r3, axis=2)
    sum_bz = np.sum((a * (a - r * c)) * inv_r3, axis=2)

    if skip_diagonal:
        np.fill_diagonal(sum_br, 0.0)
        np.fill_diagonal(sum_bz, 0.0)

    fac = (MU0 * i_fil / (2.0 * PI)) * dphi
    br = sum_br @ fac
    bz = sum_bz @ fac
    return br, bz


def run_stage2(verbose: bool = True) -> Stage2Result:
    """Execute Stage 2 verification gate."""
    ci_arr, r_fil, z_fil, i_fil = _build_filaments(nr=3, nz=6)
    br_fil, bz_fil = _field_from_filaments(
        r_fil, z_fil, r_fil, z_fil, i_fil, skip_diagonal=True, n_phi=24
    )

    coil_results: list[CoilAuditResult] = []
    total_cond_kg = 0.0
    total_e_mag = 0.0
    sum_fz = 0.0
    all_ok = True

    for ci, coil in enumerate(STAGE2_COILS):
        turns = coil.turns
        a_wind = coil.length * (coil.r2 - coil.r1)
        a_cond_req = turns * (12.0e-3 * 0.50e-3)
        fill_fac = a_cond_req / a_wind
        j_eng = coil.ni / a_wind / 1.0e6
        r_avg = coil.r_avg
        l_cond_m = turns * 2.0 * PI * r_avg
        m_cond = l_cond_m * 0.0478
        total_cond_kg += m_cond

        mask = ci_arr == ci
        br_c = br_fil[mask]
        bz_c = bz_fil[mask]
        r_c = r_fil[mask]
        i_c = i_fil[mask]

        btot_max = float(np.max(np.sqrt(br_c**2 + bz_c**2)))
        br_max = float(np.max(np.abs(br_c)))
        fz_tot = float(np.sum(-2.0 * PI * r_c * i_c * br_c))
        sigma_max = float(np.max((coil.ni / a_wind) * np.abs(bz_c) * r_c / 1.0e6))
        sum_fz += fz_tot

        ic_40k = 2.0 * (1800.0 / ((1.0 + (br_max / 1.2)) ** 0.85))
        load_frac = coil.i_op / ic_40k
        l_self = (MU0 * turns * turns * PI * r_avg * r_avg) / (coil.length + 0.9 * r_avg)
        e_self = 0.5 * l_self * coil.i_op * coil.i_op
        total_e_mag += e_self

        ok = (fill_fac <= 0.85) and (load_frac <= 0.45) and (sigma_max <= 200.0)
        if not ok:
            all_ok = False

        coil_results.append(
            CoilAuditResult(
                name=coil.name,
                turns=turns,
                i_op_a=coil.i_op,
                fill_factor=fill_fac,
                j_eng_amm2=j_eng,
                b_max_t=btot_max,
                br_max_t=br_max,
                ic_40k_a=ic_40k,
                load_fraction=load_frac,
                fz_kn=fz_tot / 1000.0,
                sigma_hoop_mpa=sigma_max,
                mass_conductor_kg=m_cond,
                l_self_h=l_self,
                e_self_mj=e_self / 1.0e6,
                passed=ok,
            )
        )

    # Centerline Bz re-check on refined coils
    r_axis = np.zeros(3, dtype=np.float64)
    z_axis = np.array([0.35, 0.95, 1.50], dtype=np.float64)
    _, bz_axis = _field_from_filaments(
        r_axis, z_axis, r_fil, z_fil, i_fil, skip_diagonal=False, n_phi=24
    )
    b_hel, b_chk, b_icr = float(bz_axis[0]), float(bz_axis[1]), float(bz_axis[2])
    mirror_ratio = b_chk / b_icr

    # Coupled series quench audit
    l_tot_coupled = 3.08
    r_dump = 2.5
    i0 = 600.0
    v_to_gnd = i0 * r_dump / 2.0
    tau_q = l_tot_coupled / r_dump
    t_det = 0.05
    int_i2 = i0 * i0 * (t_det + tau_q / 2.0)
    a_cu = 12.0e-3 * 0.28e-3
    int_j2 = int_i2 / (a_cu * a_cu)
    g_200k = 3.5e16
    quench_ok = (v_to_gnd <= 1000.0) and (int_j2 < g_200k)
    if not quench_ok:
        all_ok = False

    # Inter-coil compression barrel stress
    sig_barrel = 165000.0 / (2.0 * PI * 0.22 * 0.006) / 1.0e6
    barrel_sf = 1100.0 / sig_barrel

    # Cryostat thermal audit (380 K warm bore, 1 series 600 A circuit)
    q_rad_40k = 0.004 * SIGMA_SB * 5.5 * (120.0**4 - 40.0**4)
    q_cond_40k = 0.28 * 0.015 * (120.0 - 40.0) * 6.0
    q_leads_40k = 2.0 * 1.1 + (600.0**2 * 15.0e-9 * 8.0)
    q_tot_40k = q_rad_40k + q_cond_40k + q_leads_40k + 3.0

    q_rad_120k = 0.0025 * SIGMA_SB * 6.0 * (380.0**4 - 120.0**4)
    q_tot_120k = q_rad_120k + 52.0 + 18.0

    cryo_ok = (30.0 / q_tot_40k >= 2.0) and (150.0 / q_tot_120k >= 1.6)
    if not cryo_ok:
        all_ok = False

    mag_cryo_mass = total_cond_kg + 290.0

    if verbose:
        print("=== STAGE 2 (PYTHON): 600 A 2-IN-HAND REBCO + 200um Cu CO-WIND ===")
        for cr in coil_results:
            print(
                f"[{cr.name}] N={cr.turns} Iop={cr.i_op_a:.0f}A | fill={cr.fill_factor*100:.0f}% "
                f"J={cr.j_eng_amm2:.1f}A/mm2 | Bmax={cr.b_max_t:.2f}T Br_max={cr.br_max_t:.2f}T | "
                f"Ic(40K)={cr.ic_40k_a:.0f}A (I/Ic={cr.load_fraction*100:.0f}%) | "
                f"Fz={cr.fz_kn:+.1f}kN | sig_hoop={cr.sigma_hoop_mpa:.0f}MPa | "
                f"m_cond={cr.mass_conductor_kg:.1f}kg | L={cr.l_self_h:.2f}H | OK={cr.passed}"
            )
        print(
            f"\nNewton 3rd Law check sum(Fz) = {sum_fz/1000.0:.2f} kN | "
            f"Total conductor mass = {total_cond_kg:.1f} kg"
        )
        print(
            f"Centerline Bz re-check: Hel={b_hel:.3f}T, Choke={b_chk:.3f}T, "
            f"ICRH={b_icr:.3f}T (Mirror ratio={mirror_ratio:.2f})"
        )
        print(
            f"Quench (L_tot=3.08H, R_dump=2.5Ohm): V_gnd=+/-{v_to_gnd:.0f}V, tau={tau_q:.2f}s | "
            f"int(J^2 dt)={int_j2:.2E} (margin={g_200k/int_j2:.2f}x) -> SAFE={quench_ok}"
        )
        print(
            f"Cryostat Loads: 40K={q_tot_40k:.2f}W (margin={30.0/q_tot_40k:.1f}x) | "
            f"120K={q_tot_120k:.1f}W (margin={150.0/q_tot_120k:.1f}x) | Mass={mag_cryo_mass:.0f}kg"
        )
        status = "ALL CHECKS PASSED" if all_ok else "FAILED"
        print(f"\n>>> STAGE 2 VERIFICATION GATE STATUS: {status} <<<")

    return Stage2Result(
        coils=tuple(coil_results),
        sum_fz_kn=sum_fz / 1000.0,
        total_conductor_kg=total_cond_kg,
        est_stored_energy_mj=total_e_mag * 1.25 / 1.0e6,
        bz_hel_t=b_hel,
        bz_choke_t=b_chk,
        bz_icrh_t=b_icr,
        mirror_ratio=mirror_ratio,
        quench_v_gnd_v=v_to_gnd,
        quench_tau_s=tau_q,
        quench_int_j2_dt=int_j2,
        quench_margin=g_200k / int_j2,
        barrel_stress_mpa=sig_barrel,
        barrel_sf=barrel_sf,
        q_load_40k_w=q_tot_40k,
        q_load_120k_w=q_tot_120k,
        magnet_cryo_mass_kg=mag_cryo_mass,
        passed=all_ok,
    )


if __name__ == "__main__":
    res = run_stage2(verbose=True)
    raise SystemExit(0 if res.passed else 1)
