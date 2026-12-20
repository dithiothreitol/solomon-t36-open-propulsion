"""Stage 5: Ship mass roll-up, three-loop radiators, and 364-day Mars mission closure."""

import math
from dataclasses import dataclass

import numpy as np
from scipy.integrate import solve_ivp

from .constants import AU_M, G0, MU_SUN, SIGMA_SB


@dataclass(frozen=True)
class LegResult:
    err: float
    r_au: float
    vr_kms: float
    dvt_kms: float
    prop_t: float
    m_final_t: float
    flip_frac: float
    a1_deg: int
    a2_deg: int
    rk8_r_au: float
    rk8_vr_kms: float
    rk8_dvt_kms: float


@dataclass(frozen=True)
class Stage5Result:
    m_unit_kg: float
    m_cluster5_t: float
    rad_area_850_m2: float
    rad_area_580_m2: float
    rad_area_375_m2: float
    rad_area_total_m2: float
    m_radiators_t: float
    m_pp_total_t: float
    alpha_kg_kwe: float
    m_dry_t: float
    m_prop_t: float
    m0_heeo_t: float
    outbound: LegResult
    m_return_start_t: float
    inbound: LegResult
    reserve_argon_t: float
    total_mission_days: int
    passed: bool


def rad_area(q_mw: float, t_k: float) -> float:
    """Two-sided radiator area using emissivity 0.88 and view/fin factor 0.85."""
    return (q_mw * 1.0e6) / (2.0 * 0.88 * 0.85 * SIGMA_SB * (t_k**4))


def _integrate_rk8(
    f_tot: float,
    isp: float,
    m0_t: float,
    t_days: int,
    r_start: float,
    v_start: float,
    v_targ: float,
    flip_frac: float,
    a1_deg: int,
    a2_deg: int,
) -> tuple[float, float, float]:
    """High-order adaptive DOP853 cross-check of a 2-phase constant-steering transfer."""
    ve = isp * G0
    mdot = f_tot / ve
    t_end = t_days * 86400.0
    t_flip = t_end * flip_frac
    a1 = math.radians(a1_deg)
    a2 = math.radians(a2_deg)

    def rhs(t: float, y: np.ndarray, ang: float) -> list[float]:
        r, vr, vt, m = y
        acc = f_tot / m
        ar = acc * math.sin(ang) + (vt * vt) / r - MU_SUN / (r * r)
        at = acc * math.cos(ang) - (vr * vt) / r
        return [vr, ar, at, -mdot]

    y0 = np.array([r_start, 0.0, v_start, m0_t * 1000.0], dtype=np.float64)
    sol1 = solve_ivp(
        lambda t, y: rhs(t, y, a1),
        (0.0, t_flip),
        y0,
        method="DOP853",
        rtol=1.0e-10,
        atol=1.0e-12,
    )
    sol2 = solve_ivp(
        lambda t, y: rhs(t, y, a2),
        (t_flip, t_end),
        sol1.y[:, -1],
        method="DOP853",
        rtol=1.0e-10,
        atol=1.0e-12,
    )
    rf, vrf, vtf, _ = sol2.y[:, -1]
    return float(rf / AU_M), float(vrf / 1000.0), float((vtf - v_targ) / 1000.0)


def solve_leg_fine(
    f_tot: float,
    isp: float,
    m0_t: float,
    t_days: int,
    r_start: float,
    v_start: float,
    r_targ: float,
    v_targ: float,
    a1_min: int,
    a1_max: int,
    a2_min: int,
    a2_max: int,
) -> LegResult:
    """Vectorized grid optimization matching sim/stage5_integration_crossaudit.ps1."""
    ve = isp * G0
    mdot = f_tot / ve
    dt = 7200.0
    n_steps = int(t_days * 12)

    a1_vals = np.arange(a1_min, a1_max + 1, 5, dtype=np.int64)
    a2_vals = np.arange(a2_min, a2_max + 1, 5, dtype=np.int64)
    a1_grid, a2_grid = np.meshgrid(a1_vals, a2_vals, indexing="ij")
    a1_rad = np.deg2rad(a1_grid).ravel()
    a2_rad = np.deg2rad(a2_grid).ravel()
    sin_a1, cos_a1 = np.sin(a1_rad), np.cos(a1_rad)
    sin_a2, cos_a2 = np.sin(a2_rad), np.cos(a2_rad)
    n_cases = a1_rad.size

    best_err = float("inf")
    best_tuple = None

    for fl in (0.44, 0.48, 0.52, 0.56, 0.60):
        nf = int(n_steps * fl)
        r = np.full(n_cases, r_start, dtype=np.float64)
        vr = np.zeros(n_cases, dtype=np.float64)
        vt = np.full(n_cases, v_start, dtype=np.float64)
        m = m0_t * 1000.0

        for step in range(n_steps):
            acc = f_tot / m
            if step < nf:
                s_ang, c_ang = sin_a1, cos_a1
            else:
                s_ang, c_ang = sin_a2, cos_a2
            ar = acc * s_ang + (vt * vt) / r - MU_SUN / (r * r)
            at = acc * c_ang - (vr * vt) / r
            vr += ar * dt
            vt += at * dt
            r += vr * dt
            m -= mdot * dt

        err = (
            (np.abs(r - r_targ) / AU_M) * 60.0
            + np.abs(vr) / 1000.0
            + np.abs(vt - v_targ) / 1000.0
        )
        idx = int(np.argmin(err))
        if float(err[idx]) < best_err:
            best_err = float(err[idx])
            best_tuple = (
                float(err[idx]),
                float(r[idx] / AU_M),
                float(vr[idx] / 1000.0),
                float((vt[idx] - v_targ) / 1000.0),
                float((m0_t * 1000.0 - m) / 1000.0),
                float(m / 1000.0),
                fl,
                int(a1_grid.ravel()[idx]),
                int(a2_grid.ravel()[idx]),
            )

    assert best_tuple is not None
    rk8_r, rk8_vr, rk8_dvt = _integrate_rk8(
        f_tot,
        isp,
        m0_t,
        t_days,
        r_start,
        v_start,
        v_targ,
        best_tuple[6],
        best_tuple[7],
        best_tuple[8],
    )
    return LegResult(
        err=best_tuple[0],
        r_au=best_tuple[1],
        vr_kms=best_tuple[2],
        dvt_kms=best_tuple[3],
        prop_t=best_tuple[4],
        m_final_t=best_tuple[5],
        flip_frac=best_tuple[6],
        a1_deg=best_tuple[7],
        a2_deg=best_tuple[8],
        rk8_r_au=rk8_r,
        rk8_vr_kms=rk8_vr,
        rk8_dvt_kms=rk8_dvt,
    )


def run_stage5(verbose: bool = True) -> Stage5Result:
    """Execute Stage 5 verification gate."""
    m_unit = 2159.0
    m_cluster5 = 5.0 * m_unit / 1000.0
    a_850 = rad_area(38.60, 850.0)
    a_580 = rad_area(2.00, 580.0)
    a_375 = rad_area(1.40, 375.0)
    m_rad_tot = (a_850 * 1.03 * 11.0 + a_580 * 1.05 * 8.0 + a_375 * 1.03 * 4.5) / 1000.0 + 4.9

    m_pp_tot = (12.0 + 10.1 + 13.0 + m_rad_tot + 7.0 + m_cluster5 + 6.0) * 1.20
    alpha_final = m_pp_tot * 1000.0 / 15000.0
    m_hab = 45.0
    m_prop = 278.0
    m_tanks = m_prop * 0.08
    m_dry_final = m_pp_tot + m_hab + m_tanks
    m0_final = m_dry_final + m_prop

    r_e = AU_M
    r_m = 1.523679 * AU_M
    v_e = math.sqrt(MU_SUN / r_e)
    v_m = math.sqrt(MU_SUN / r_m)

    outbound = solve_leg_fine(442.8, 4500.0, m0_final, 176, r_e, v_e, r_m, v_m, 35, 70, -105, -70)
    m_ret0 = outbound.m_final_t - 8.0
    inbound = solve_leg_fine(406.0, 5000.0, m_ret0, 148, r_m, v_m, r_e, v_e, -140, -95, 60, 115)
    reserve = inbound.m_final_t - m_dry_final
    total_days = 176 + 40 + 148

    passed = (
        (reserve >= 11.0)
        and (alpha_final <= 6.5)
        and (abs(outbound.r_au - 1.524) < 0.015)
        and (abs(inbound.r_au - 1.000) < 0.015)
        and (abs(outbound.vr_kms) < 0.8)
        and (abs(inbound.vr_kms) < 0.8)
    )

    if verbose:
        print("=== STAGE 5 (PYTHON): SHIP INTEGRATION & 364-DAY MARS CLOSURE ===")
        print(
            f"Single SOLOMON-T36 = {m_unit:.0f} kg | 5-unit cluster = {m_cluster5:.2f} t | "
            f"3-loop Radiators = {a_850+a_580+a_375:.0f} m2 ({m_rad_tot:.1f} t)"
        )
        print(
            f"Power+Propulsion = {m_pp_tot:.1f} t (alpha={alpha_final:.2f} kg/kWe) | "
            f"Ship Dry = {m_dry_final:.1f} t | Ar Prop = {m_prop:.0f} t | HEEO m0 = {m0_final:.1f} t"
        )
        print(
            f"OUTBOUND (176d, 442.8N, 4500s, fl={outbound.flip_frac} a={outbound.a1_deg}/{outbound.a2_deg}): "
            f"r={outbound.r_au:.3f}AU (DOP853={outbound.rk8_r_au:.3f}AU), vr={outbound.vr_kms:.2f}km/s, "
            f"dvt={outbound.dvt_kms:.2f}km/s | prop={outbound.prop_t:.1f}t | m_arr={outbound.m_final_t:.1f}t"
        )
        print(f"MARS OPS (40d stay + 8.0t Ar orbit ops): m_ret_start={m_ret0:.1f}t")
        print(
            f"RETURN   (148d, 406.0N, 5000s, fl={inbound.flip_frac} a={inbound.a1_deg}/{inbound.a2_deg}): "
            f"r={inbound.r_au:.3f}AU (DOP853={inbound.rk8_r_au:.3f}AU), vr={inbound.vr_kms:.2f}km/s, "
            f"dvt={inbound.dvt_kms:.2f}km/s | prop={inbound.prop_t:.1f}t | m_end={inbound.m_final_t:.1f}t"
        )
        print(
            f"UNUSED ARGON RESERVE = +{reserve:.1f} t ({reserve/m_prop*100:.1f}%) | "
            f"Total Crew Mission = {total_days} days ({total_days/30.44:.1f} months)"
        )
        status = "ALL END-TO-END CHECKS PASSED" if passed else "FAILED"
        print(f"\n>>> STAGE 5 VERIFICATION GATE STATUS: {status} <<<")

    return Stage5Result(
        m_unit_kg=m_unit,
        m_cluster5_t=m_cluster5,
        rad_area_850_m2=a_850,
        rad_area_580_m2=a_580,
        rad_area_375_m2=a_375,
        rad_area_total_m2=a_850 + a_580 + a_375,
        m_radiators_t=m_rad_tot,
        m_pp_total_t=m_pp_tot,
        alpha_kg_kwe=alpha_final,
        m_dry_t=m_dry_final,
        m_prop_t=m_prop,
        m0_heeo_t=m0_final,
        outbound=outbound,
        m_return_start_t=m_ret0,
        inbound=inbound,
        reserve_argon_t=reserve,
        total_mission_days=total_days,
        passed=passed,
    )


if __name__ == "__main__":
    res = run_stage5(verbose=True)
    raise SystemExit(0 if res.passed else 1)
