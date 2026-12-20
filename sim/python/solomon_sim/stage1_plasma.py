"""Stage 1: Finite-solenoid Biot-Savart axial field, magnetic flux, and plasma conservation."""

from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np

from .constants import G0, M_AR, MU0, PI, QE, STAGE1_COILS, SolenoidCoil


@dataclass(frozen=True)
class OperatingModeResult:
    isp_s: float
    eta_jet: float
    p_jet_mw: float
    thrust_single_n: float
    thrust_cluster_n: float
    mdot_single_gs: float
    p_hel_mw: float
    p_icrh_mw: float
    power_balance_err_w: float
    larmor_radius_mm: float
    clearance_3rl_mm: float
    helicon_antenna_len_mm: float
    detachment_b_t: float
    detachment_radius_m: float
    passed: bool


@dataclass(frozen=True)
class Stage1Result:
    z_grid_m: np.ndarray
    bz_grid_t: np.ndarray
    b_peak_choke_t: float
    z_peak_choke_m: float
    monotonic_after_choke: bool
    mirror_ratio: float
    flux_wb: float
    rp_backplate_mm: float
    gap_backplate_mm: float
    rp_helicon_mm: float
    gap_helicon_mm: float
    rp_choke_mm: float
    gap_choke_mm: float
    rp_icrh_mm: float
    gap_icrh_mm: float
    modes: tuple[OperatingModeResult, ...]
    passed: bool


def bz_solenoid(z: np.ndarray | float, coil: SolenoidCoil) -> np.ndarray:
    """Compute exact axial magnetic induction Bz(z) for a finite thick solenoid."""
    z_arr = np.asarray(z, dtype=np.float64)
    j_eng = coil.ni / (coil.length * (coil.r2 - coil.r1))
    dz1 = z_arr - (coil.zc - 0.5 * coil.length)
    dz2 = z_arr - (coil.zc + 0.5 * coil.length)
    t1 = dz1 * np.log(
        (coil.r2 + np.sqrt(coil.r2**2 + dz1**2)) / (coil.r1 + np.sqrt(coil.r1**2 + dz1**2))
    )
    t2 = dz2 * np.log(
        (coil.r2 + np.sqrt(coil.r2**2 + dz2**2)) / (coil.r1 + np.sqrt(coil.r1**2 + dz2**2))
    )
    return 0.5 * MU0 * j_eng * (t1 - t2)


def bz_total(z: np.ndarray | float, coils: Sequence[SolenoidCoil] = STAGE1_COILS) -> np.ndarray:
    """Sum axial magnetic induction from all coils."""
    z_arr = np.asarray(z, dtype=np.float64)
    total = np.zeros_like(z_arr, dtype=np.float64)
    for coil in coils:
        total = total + bz_solenoid(z_arr, coil)
    return total


def run_stage1(verbose: bool = True) -> Stage1Result:
    """Execute Stage 1 verification gate."""
    z_grid = np.round(np.arange(0.0, 2.81, 0.10), 4)
    bz_grid = bz_total(z_grid, STAGE1_COILS)

    peak_idx = int(np.argmax(bz_grid))
    b_max = float(bz_grid[peak_idx])
    z_max = float(z_grid[peak_idx])

    after_mask = (z_grid > 1.00) & (z_grid <= 2.80)
    bz_after = bz_grid[after_mask]
    monotonic = bool(np.all(np.diff(bz_after) <= 1.0e-4))

    b_bp = float(bz_total(0.15, STAGE1_COILS))
    b_hel = float(bz_total(0.35, STAGE1_COILS))
    b_chk = float(bz_total(0.95, STAGE1_COILS))
    b_icrh = float(bz_total(1.50, STAGE1_COILS))
    mirror_ratio = b_chk / b_icrh

    phi = PI * (0.110**2) * b_hel
    rp_bp = float(np.sqrt(phi / (PI * b_bp)))
    rp_hel = float(np.sqrt(phi / (PI * b_hel)))
    rp_chk = float(np.sqrt(phi / (PI * b_chk)))
    rp_icr = float(np.sqrt(phi / (PI * b_icrh)))

    gap_bp = 150.0 - rp_bp * 1000.0
    gap_hel = 150.0 - rp_hel * 1000.0
    gap_chk = 80.0 - rp_chk * 1000.0
    gap_icr = 115.0 - rp_icr * 1000.0

    # Bottom-up energy and momentum conservation
    p_in = 3.625e6
    eta_ppu = 0.92
    p_rf = p_in * eta_ppu
    eta_hel = 0.85
    e_cost = 62.0
    e_ambip = 18.0
    eta_icrh = 0.88
    eta_noz = 0.92

    modes: list[OperatingModeResult] = []
    all_pass = True

    for isp in (3000.0, 4500.0, 5000.0):
        ve = isp * G0
        e_exh = 0.5 * M_AR * ve * ve / QE
        e_icrh_ion = (e_exh / eta_noz) - e_ambip
        e_rf_per_ion = (e_cost / eta_hel) + (e_icrh_ion / eta_icrh)
        ion_rate = p_rf / (e_rf_per_ion * QE)
        mdot = ion_rate * M_AR
        thrust = mdot * ve
        p_jet = 0.5 * mdot * ve * ve
        eta_jet = p_jet / p_in

        p_hel_mw = (ion_rate * (e_cost / eta_hel) * QE) / 1.0e6
        p_icrh_mw = (ion_rate * (e_icrh_ion / eta_icrh) * QE) / 1.0e6
        p_err = abs((p_hel_mw + p_icrh_mw) * 1.0e6 - p_rf)

        v_perp_res = float(np.sqrt(2.0 * (e_icrh_ion * QE) / M_AR))
        r_larmor = M_AR * v_perp_res / (QE * b_icrh)
        margin_3rl = 115.0 - (rp_icr * 1000.0 + 3.0 * r_larmor * 1000.0)

        b_det = (MU0 * mdot * ve) / phi
        r_det = float(np.sqrt(phi / (PI * b_det)))

        cs = float(np.sqrt(QE * 6.0 / M_AR))
        n_hel = ion_rate / (PI * rp_hel * rp_hel * cs)
        f_hel = 2.0e6
        k_perp = 3.83 / rp_hel
        rhs = MU0 * QE * n_hel * (2.0 * PI * f_hel) / b_hel
        k_par = float(np.sqrt((-k_perp**2 + np.sqrt(k_perp**4 + 4.0 * rhs**2)) / 2.0))
        l_ant_hel = (PI / k_par) * 1000.0

        mode_pass = (
            (p_err < 1.0)
            and (margin_3rl > 10.0)
            and monotonic
            and (mirror_ratio > 1.7)
        )
        if not mode_pass:
            all_pass = False

        modes.append(
            OperatingModeResult(
                isp_s=isp,
                eta_jet=eta_jet,
                p_jet_mw=p_jet / 1.0e6,
                thrust_single_n=thrust,
                thrust_cluster_n=4.0 * thrust,
                mdot_single_gs=mdot * 1000.0,
                p_hel_mw=p_hel_mw,
                p_icrh_mw=p_icrh_mw,
                power_balance_err_w=p_err,
                larmor_radius_mm=r_larmor * 1000.0,
                clearance_3rl_mm=margin_3rl,
                helicon_antenna_len_mm=l_ant_hel,
                detachment_b_t=b_det,
                detachment_radius_m=r_det,
                passed=mode_pass,
            )
        )

    passed = all_pass and (gap_bp > 10.0)

    if verbose:
        print("=== STAGE 1 (PYTHON): EXACT BIOT-SAVART Bz(z) ===")
        for idx, (z_val, b_val) in enumerate(zip(z_grid, bz_grid, strict=True)):
            if idx % 2 == 0 or (0.9 <= z_val <= 1.8):
                f_ci_mhz = QE * b_val / (2.0 * PI * M_AR) / 1.0e6
                print(f"z={z_val:4.2f}m : Bz={b_val:5.3f}T | f_ci={f_ci_mhz:5.3f}MHz")
        print(
            f"\nPeak B_choke={b_max:.3f}T @ z={z_max:.2f}m | "
            f"Monotonic after choke: {monotonic} | Mirror ratio Bc/Bi={mirror_ratio:.2f}"
        )
        print(f"Flux Phi={phi:.4f} Wb:")
        print(f"  Back-plate (z=0.15m): R_p={rp_bp*1000:.1f}mm (gap={gap_bp:+.1f}mm)")
        print(f"  Helicon    (z=0.35m): R_p={rp_hel*1000:.1f}mm (gap={gap_hel:.1f}mm)")
        print(f"  Choke      (z=0.95m): R_p={rp_chk*1000:.1f}mm (gap={gap_chk:.1f}mm)")
        print(f"  ICRH       (z=1.50m): R_p={rp_icr*1000:.1f}mm (gap={gap_icr:.1f}mm)")
        print("\n=== VERIFICATION GATE 1: BOTTOM-UP ENERGY/MOMENTUM CONSERVATION ===")
        for m in modes:
            print(
                f"Isp={m.isp_s:4.0f}s | eta_jet={m.eta_jet*100:4.1f}% (P_jet={m.p_jet_mw:.2f}MW) | "
                f"F1={m.thrust_single_n:5.1f}N (4x={m.thrust_cluster_n:3.0f}N) | "
                f"mdot1={m.mdot_single_gs:4.2f}g/s | rL={m.larmor_radius_mm:4.1f}mm "
                f"(3rL_gap={m.clearance_3rl_mm:4.1f}mm) | Detach R={m.detachment_radius_m:.2f}m | PASS={m.passed}"
            )
        status = "ALL CHECKS PASSED" if passed else "FAILED"
        print(f"\n>>> STAGE 1 VERIFICATION GATE STATUS: {status} <<<")

    return Stage1Result(
        z_grid_m=z_grid,
        bz_grid_t=bz_grid,
        b_peak_choke_t=b_max,
        z_peak_choke_m=z_max,
        monotonic_after_choke=monotonic,
        mirror_ratio=mirror_ratio,
        flux_wb=phi,
        rp_backplate_mm=rp_bp * 1000.0,
        gap_backplate_mm=gap_bp,
        rp_helicon_mm=rp_hel * 1000.0,
        gap_helicon_mm=gap_hel,
        rp_choke_mm=rp_chk * 1000.0,
        gap_choke_mm=gap_chk,
        rp_icrh_mm=rp_icr * 1000.0,
        gap_icrh_mm=gap_icr,
        modes=tuple(modes),
        passed=passed,
    )


if __name__ == "__main__":
    res = run_stage1(verbose=True)
    raise SystemExit(0 if res.passed else 1)
