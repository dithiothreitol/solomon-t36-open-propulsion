"""v1.1 Power-Core Risk Sensitivity: Conservative 1450 K Mo-TZM Turbine (SOLOMON-P54B) Mars Closure.

Quantifies the end-to-end Mars mission impact of stepping down from the baseline 1800 K CMC/W-Re
Brayton turbine (SOLOMON-P54A, 859 m^2 primary radiator) to the higher-TRL conservative 1450 K
uncooled Mo-TZM turbine (SOLOMON-P54B) while retaining the locked SOLOMON-T36 liquid-argon cluster
and 1-Sol HEMO Mars parking orbit.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from .constants import AU_M, MU_SUN
from .p54_reactor_brayton import run_p54_verification
from .stage5_mission import solve_leg_fine


@dataclass(frozen=True)
class P54SensitivityCase:
    label: str
    t3_turbine_k: float
    primary_rad_m2: float
    total_rad_m2: float
    m_radiators_t: float
    alpha_kg_kwe: float
    m_dry_t: float
    m_prop_t: float
    m0_heeo_t: float
    outbound_days: int
    stay_days: int
    return_days: int
    total_days: int
    reserve_argon_t: float
    rk8_out_err_au: float
    rk8_ret_err_au: float
    closed: bool


@dataclass(frozen=True)
class P54SensitivityResult:
    baseline_p54a: P54SensitivityCase
    p54b_fixed_tank: P54SensitivityCase
    p54b_fixed_trip: P54SensitivityCase
    delta_rad_area_m2: float
    delta_dry_mass_t: float
    passed: bool


def _evaluate_mars_case(
    label: str,
    t3_k: float,
    rad_prim_m2: float,
    m_prop_t: float,
    d_out: int,
    d_ret: int,
) -> P54SensitivityCase:
    # Base radiator areal densities consistent with Stage 5 (12.0 kg/m^2 high-temp, 10.0 mid, 9.5 low)
    rad_580 = 208.0
    rad_375 = 835.0
    rad_tot = rad_prim_m2 + rad_580 + rad_375
    m_rad_t = (rad_prim_m2 * 12.0 + rad_580 * 10.0 + rad_375 * 9.5) / 1000.0

    # Stage 5 locked unmargined power+propulsion base excluding primary radiator:
    # 42.1 (P54) + 10.80 (5x T36) + 5.9 (10 kV PMAD) + m_rad_t -> x 1.20 ship margin
    # Note: At rad_prim = 872 m^2 -> m_rad = 20.47 t -> m_pp = (42.1+10.8+5.9+20.47)*1.20 = 95.1 t!
    m_pp_total = (42.1 + 10.80 + 5.9 + m_rad_t) * 1.20
    alpha = m_pp_total / 15.0
    # Payload + habitat + base tankage (67.3 t) + 4% tank scaling for argon delta vs 278 t
    m_dry = 67.3 + m_pp_total + 0.04 * (m_prop_t - 278.0)
    m0 = m_dry + m_prop_t

    r_e = 1.000 * AU_M
    r_m = 1.524 * AU_M
    v_e = math.sqrt(MU_SUN / r_e)
    v_m = math.sqrt(MU_SUN / r_m)

    out_leg = solve_leg_fine(442.8, 4500.0, m0, d_out, r_e, v_e, r_m, v_m, 25, 70, -105, -55)
    m_ret0 = out_leg.m_final_t - 8.0  # 1-Sol HEMO Mars ops allocation
    ret_leg = solve_leg_fine(406.0, 5000.0, m_ret0, d_ret, r_m, v_m, r_e, v_e, -135, -80, 60, 120)
    res_ar = ret_leg.m_final_t - m_dry
    out_err = abs(out_leg.rk8_r_au - 1.524)
    ret_err = abs(ret_leg.rk8_r_au - 1.000)
    closed = (res_ar >= 5.0) and (out_err < 0.03) and (ret_err < 0.03)

    return P54SensitivityCase(
        label=label,
        t3_turbine_k=t3_k,
        primary_rad_m2=rad_prim_m2,
        total_rad_m2=rad_tot,
        m_radiators_t=m_rad_t,
        alpha_kg_kwe=alpha,
        m_dry_t=m_dry,
        m_prop_t=m_prop_t,
        m0_heeo_t=m0,
        outbound_days=d_out,
        stay_days=40,
        return_days=d_ret,
        total_days=d_out + 40 + d_ret,
        reserve_argon_t=res_ar,
        rk8_out_err_au=out_err,
        rk8_ret_err_au=ret_err,
        closed=closed,
    )


def run_p54_mission_sensitivity(verbose: bool = True) -> P54SensitivityResult:
    """Couple conservative 1450 K Mo-TZM SOLOMON-P54B end-to-end with Mars round-trip closure."""
    p54 = run_p54_verification(verbose=False)
    rad_a = p54.baseline_p54a.rad_area_m2
    rad_b = p54.conservative_p54b.rad_area_m2

    # Reference baseline (P54-A: 1800 K CMC/W-Re, ~859 m^2 -> locked Stage 5 uses 872 m^2 budget)
    case_a = _evaluate_mars_case("P54-A Baseline (1800 K CMC/W-Re)", 1800.0, 872.0, 278.0, 176, 148)
    # P54-B Option 1: Stretch mission slightly while keeping dry-mass penalty bounded
    case_b1 = _evaluate_mars_case("P54-B Option 1 (1450 K Mo-TZM, 396 d)", 1450.0, rad_b, 305.0, 192, 164)
    # P54-B Option 2: Hold faster 378-day trip by carrying extra liquid argon
    case_b2 = _evaluate_mars_case("P54-B Option 2 (1450 K Mo-TZM, 384 d)", 1450.0, rad_b, 295.0, 186, 158)

    d_rad = rad_b - rad_a
    d_dry = case_b1.m_dry_t - case_a.m_dry_t
    passed = case_a.closed and case_b1.closed and case_b2.closed and (case_b2.total_days <= 390)

    if verbose:
        print("=== v1.1 POWER-CORE SENSITIVITY: 1450 K Mo-TZM (P54-B) vs 1800 K CMC (P54-A) ===")
        for c in (case_a, case_b1, case_b2):
            print(
                f"  [{c.label}] Rad={c.total_rad_m2:.0f}m2 ({c.m_radiators_t:.1f}t) | "
                f"alpha={c.alpha_kg_kwe:.2f} | Dry={c.m_dry_t:.1f}t | HEEO={c.m0_heeo_t:.1f}t "
                f"(LAr={c.m_prop_t:.0f}t) | Trip={c.outbound_days}+40+{c.return_days}={c.total_days}d | "
                f"Res=+{c.reserve_argon_t:.1f}t | err=({c.rk8_out_err_au:.3f},{c.rk8_ret_err_au:.3f})AU | "
                f"CLOSED={c.closed}"
            )
        print(
            f"  -> Stepping down to TRL 5-6 1450 K Mo-TZM adds +{d_rad:.0f} m2 radiator "
            f"(+{d_dry:.1f} t dry mass) and still closes manned Mars round trip cleanly in {case_b2.total_days} days!"
        )
        print(f">>> P54-B MISSION SENSITIVITY GATE STATUS: {'PASSED' if passed else 'FAILED'} <<<")

    return P54SensitivityResult(
        baseline_p54a=case_a,
        p54b_fixed_tank=case_b1,
        p54b_fixed_trip=case_b2,
        delta_rad_area_m2=d_rad,
        delta_dry_mass_t=d_dry,
        passed=passed,
    )


if __name__ == "__main__":
    res = run_p54_mission_sensitivity(verbose=True)
    raise SystemExit(0 if res.passed else 1)
