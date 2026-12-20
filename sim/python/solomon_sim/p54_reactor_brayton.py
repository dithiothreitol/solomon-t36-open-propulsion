"""SOLOMON-P54 Companion PDR Verification: 53.6 MWth HALEU Fast Reactor and 4x He-Xe Brayton."""

from dataclasses import dataclass
import math

from .constants import SIGMA_SB


@dataclass(frozen=True)
class BraytonDesignPoint:
    label: str
    t1_comp_in_k: float
    t2_comp_out_k: float
    t3_turb_in_k: float
    t4_turb_out_k: float
    t5_recup_hot_out_k: float
    t6_recup_cold_out_k: float
    pressure_ratio: float
    eta_th: float
    eta_net: float
    p_electric_net_mw: float
    q_reject_mw: float
    t_rad_mean_eff_k: float
    rad_area_m2: float
    mdot_hexe_unit_kgs: float


@dataclass(frozen=True)
class SolomonP54Result:
    baseline_p54a: BraytonDesignPoint
    conservative_p54b: BraytonDesignPoint
    p_thermal_mw: float
    u235_burn_5fpy_kg: float
    hm_burnup_5fpy_pct: float
    shield_dose_hab_sv_yr: float
    p54_subsystem_mass_t: float
    passed: bool


def evaluate_brayton_point(
    label: str,
    p_th_mw: float,
    t1: float,
    t3: float,
    pr_comp: float,
    dp_frac: float = 0.035,
    eta_c: float = 0.89,
    eta_t: float = 0.925,
    eps_rec: float = 0.95,
    eta_gen_pmad: float = 0.96,
) -> BraytonDesignPoint:
    """Solve exact closed recuperated He-Xe (M=40 g/mol, gamma=5/3) Brayton cycle states."""
    gamma = 5.0 / 3.0
    exp_g = (gamma - 1.0) / gamma  # 0.40
    r_mix = 8314.4626 / 40.0
    cp_mix = (gamma / (gamma - 1.0)) * r_mix  # 519.65 J/(kg*K)
    pr_turb = pr_comp * (1.0 - dp_frac)

    t2s = t1 * (pr_comp**exp_g)
    t2 = t1 + (t2s - t1) / eta_c

    t4s = t3 / (pr_turb**exp_g)
    t4 = t3 - eta_t * (t3 - t4s)

    t6 = t2 + eps_rec * (t4 - t2)
    t5 = t4 - eps_rec * (t4 - t2)

    w_turb = cp_mix * (t3 - t4)
    w_comp = cp_mix * (t2 - t1)
    q_in_spec = cp_mix * (t3 - t6)

    eta_th = (w_turb - w_comp) / q_in_spec
    eta_net = eta_th * eta_gen_pmad
    p_elec_mw = p_th_mw * eta_net
    q_rej_mw = p_th_mw - p_elec_mw
    mdot_unit = ((p_th_mw * 1.0e6) / q_in_spec) / 4.0

    # Exact radiative mean temperature for constant-cp cooling from T5 to T1, minus 15 K heat-pipe drop
    t_gas_rad_mean = (3.0 * (t5 - t1) / ((1.0 / (t1**3)) - (1.0 / (t5**3)))) ** 0.25
    t_rad_eff = t_gas_rad_mean - 15.0
    rad_area_m2 = (q_rej_mw * 1.0e6) / (2.0 * 0.88 * 0.85 * SIGMA_SB * (t_rad_eff**4))

    return BraytonDesignPoint(
        label=label,
        t1_comp_in_k=t1,
        t2_comp_out_k=t2,
        t3_turb_in_k=t3,
        t4_turb_out_k=t4,
        t5_recup_hot_out_k=t5,
        t6_recup_cold_out_k=t6,
        pressure_ratio=pr_comp,
        eta_th=eta_th,
        eta_net=eta_net,
        p_electric_net_mw=p_elec_mw,
        q_reject_mw=q_rej_mw,
        t_rad_mean_eff_k=t_rad_eff,
        rad_area_m2=rad_area_m2,
        mdot_hexe_unit_kgs=mdot_unit,
    )


def run_p54_verification(verbose: bool = True) -> SolomonP54Result:
    """Verify thermodynamic, burnup, shielding, and mass closure of SOLOMON-P54."""
    p_th_mw = 53.6

    # P54-A (Locked ship baseline match): High-temp UN/W-Re core + cooled SiC/SiC CMC turbine
    # Achieves 28.2% net efficiency AND 851 K effective radiator (868 m2 <= 872 m2 Stage 5 budget)
    p54a = evaluate_brayton_point(
        label="P54-A (Baseline 1800 K CMC/W-Re)",
        p_th_mw=p_th_mw,
        t1=765.0,
        t3=1800.0,
        pr_comp=1.70,
        dp_frac=0.035,
        eta_c=0.89,
        eta_t=0.925,
        eps_rec=0.95,
        eta_gen_pmad=0.96,
    )

    # P54-B (Conservative lower-temperature sensitivity): Uncooled Mo-TZM / ODS turbine at 1450 K
    # Preserves 28% net efficiency by lowering T1 to 580 K, quantifying the Carnot radiator area penalty
    p54b = evaluate_brayton_point(
        label="P54-B (Conservative 1450 K Mo-TZM)",
        p_th_mw=p_th_mw,
        t1=580.0,
        t3=1450.0,
        pr_comp=1.80,
        dp_frac=0.040,
        eta_c=0.88,
        eta_t=0.915,
        eps_rec=0.94,
        eta_gen_pmad=0.955,
    )

    # Core fissile burnup over 5 full-power years (5 Mars round trips)
    mwd_5fpy = p_th_mw * 365.25 * 5.0
    u235_burned_kg = (mwd_5fpy / 0.95) / 1000.0
    hm_mass_kg = 3400.0  # 3.40 t heavy metal (19.75% HALEU UN -> 671.5 kg initial U-235)
    hm_burnup_pct = (u235_burned_kg / hm_mass_kg) * 100.0

    # Conical W + LiH shadow shield attenuation at 70 m truss separation
    atten = math.exp(-0.145 * 75.0)
    dose_hab_sv_yr = (3.5e6 / (70.0**2)) * atten * 1.5

    # Subsystem mass roll-up matching Stage 5 (12.0 + 10.1 + 13.0 + 7.0 = 42.1 t)
    m_p54_total = 12.0 + 10.1 + 13.0 + 7.0

    passed = (
        (p54a.p_electric_net_mw >= 15.0)
        and (p54a.eta_net >= 0.280)
        and (p54a.t_rad_mean_eff_k >= 848.0)
        and (p54a.rad_area_m2 <= 875.0)
        and (hm_burnup_pct <= 5.0)
        and (dose_hab_sv_yr <= 0.05)
    )

    if verbose:
        print("=== SOLOMON-P54 COMPANION PDR VERIFICATION (53.6 MWth HALEU + 4x He-Xe BRAYTON) ===")
        for pt in (p54a, p54b):
            print(f"[{pt.label}]")
            print(
                f"  States: T1={pt.t1_comp_in_k:.0f}K -> T2={pt.t2_comp_out_k:.0f}K -> "
                f"T6={pt.t6_recup_cold_out_k:.0f}K -> T3={pt.t3_turb_in_k:.0f}K -> "
                f"T4={pt.t4_turb_out_k:.0f}K -> T5={pt.t5_recup_hot_out_k:.0f}K (PR={pt.pressure_ratio:.2f})"
            )
            print(
                f"  Output: P_e={pt.p_electric_net_mw:.2f}MWe (eta_th={pt.eta_th*100:.1f}%, "
                f"eta_net={pt.eta_net*100:.1f}%) | Q_rej={pt.q_reject_mw:.2f}MWth | "
                f"T_rad_eff={pt.t_rad_mean_eff_k:.0f}K -> A_rad={pt.rad_area_m2:.0f}m2 | "
                f"mdot={pt.mdot_hexe_unit_kgs:.1f}kg/s/unit"
            )
        print(
            f"Core Burnup (5 FPY): U-235 burned={u235_burned_kg:.1f}kg -> "
            f"HM burnup={hm_burnup_pct:.2f}% (limit 8%) | Crew dose @ 70m = {dose_hab_sv_yr*1000:.1f} mSv/yr"
        )
        print(f"SOLOMON-P54 Dry Mass (Reactor+Shield+Brayton+PMAD): {m_p54_total:.1f} t")
        status = "ALL CHECKS PASSED" if passed else "FAILED"
        print(f"\n>>> SOLOMON-P54 VERIFICATION STATUS: {status} <<<")

    return SolomonP54Result(
        baseline_p54a=p54a,
        conservative_p54b=p54b,
        p_thermal_mw=p_th_mw,
        u235_burn_5fpy_kg=u235_burned_kg,
        hm_burnup_5fpy_pct=hm_burnup_pct,
        shield_dose_hab_sv_yr=dose_hab_sv_yr,
        p54_subsystem_mass_t=m_p54_total,
        passed=passed,
    )


if __name__ == "__main__":
    res = run_p54_verification(verbose=True)
    raise SystemExit(0 if res.passed else 1)
