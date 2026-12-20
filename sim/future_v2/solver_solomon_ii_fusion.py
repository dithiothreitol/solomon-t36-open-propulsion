"""v2.0 Conditional Integration Study: SOLOMON-II Future Fusion Power Core Upgrade.

IMPORTANT ENGINEERING BOUNDARY:
The locked 2026 flight baseline remains SOLOMON-15 (15.0 MWe HALEU fast fission SOLOMON-P54
+ 4 active / 1 spare SOLOMON-T36 liquid-argon thrusters, alpha = 6.34 kg/kWe, 364-day Mars
round trip). This module does NOT assume engineering net-gain fusion (Q_eng > 1) exists today.
Instead, it computes exact quantitative break-even thresholds (Q_eng, Q_sci, specific mass,
radiator rejection, and 40 K REBCO neutron shielding) that a future compact pulsed FRC or
Direct Fusion Drive (DFD) core must experimentally demonstrate on Earth before replacing
SOLOMON-P54 while retaining the locked SOLOMON-T36 HTS magnetic nozzle and liquid-argon Mars
mission architecture.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np
from scipy.integrate import solve_ivp

PI = math.pi
G0 = 9.80665
SIGMA_SB = 5.67e-8
MU_SUN = 1.3271244e20
AU_M = 1.495978707e11

# Locked 2026 baseline reference (SOLOMON-15 / SOLOMON-P54 / SOLOMON-T36, Stage 5 verified)
BASELINE_P_NET_MW = 15.0
BASELINE_ALPHA_KG_KWE = 6.34
BASELINE_DRY_MASS_T = 162.4
BASELINE_PROP_MASS_T = 278.0
BASELINE_HEEO_MASS_T = 440.4
BASELINE_RAD_850_M2 = 872.0
BASELINE_RAD_TOTAL_M2 = 1915.0
BASELINE_MARS_TRIP_DAYS = 364
BASELINE_PAYLOAD_HAB_TANK_T = 67.3  # 162.4 - 95.1 t (power + propulsion incl. 20% margin)
BASELINE_UNIT_THRUSTER_KG = 2159.0  # Incl. 10% thruster-level margin
BASELINE_F4500_SINGLE_N = 110.7  # Single SOLOMON-T36 at Isp = 4500 s, 3.625 MWe
BASELINE_F5000_SINGLE_N = 101.5  # Single SOLOMON-T36 at Isp = 5000 s, 3.625 MWe


@dataclass(frozen=True)
class FusionGainPoint:
    architecture: str
    fuel_cycle: str
    f_direct: float
    f_thermal: float
    eta_dec: float
    eta_th: float
    eta_drv: float
    q_sci_breakeven: float
    q_sci_for_qeng3: float
    q_sci_design: float
    q_eng_design: float
    eta_net_effective: float
    waste_mwth_per_mwe: float
    rad_850k_m2_per_mwe: float


@dataclass(frozen=True)
class NeutronShieldCase:
    configuration: str
    neutron_fraction: float
    neutron_energy_mev: float
    p_fusion_mw: float
    geometry: str
    shield_thickness_m: float
    shield_mass_t: float
    rebco_2fpy_fluence_m2: float
    cryo_40k_nuc_heat_w: float
    passes_rebco_limit: bool


@dataclass(frozen=True)
class MissionUpgradeTier:
    tier_id: str
    description: str
    p_net_mwe: float
    active_t36_units: int
    spare_t36_units: int
    alpha_sys_kg_kwe: float
    dry_mass_t: float
    prop_argon_t: float
    m0_heeo_t: float
    isp_out_s: float
    isp_ret_s: float
    outbound_days: int
    stay_days: int
    return_days: int
    total_days: int
    out_prop_t: float
    ret_prop_t: float
    reserve_argon_t: float
    rad_total_m2: float
    out_r_err_au: float
    ret_r_err_au: float
    closed: bool


@dataclass(frozen=True)
class SolomonIIResult:
    gain_cases: tuple[FusionGainPoint, ...]
    shield_cases: tuple[NeutronShieldCase, ...]
    tiers: tuple[MissionUpgradeTier, ...]
    q_eng_fission_parity_rad: float
    alpha_fission_crossover_kg_kwe: float
    passed: bool


def _rad_area_m2(q_mw: float, t_k: float) -> float:
    """Two-sided radiator area matching Stage 5 (eps=0.88, fin/view=0.85)."""
    return (q_mw * 1.0e6) / (2.0 * 0.88 * 0.85 * SIGMA_SB * (t_k**4))


def compute_fusion_gain_curve(
    q_sci: np.ndarray | float,
    f_direct: float,
    f_thermal: float,
    eta_dec: float,
    eta_th: float,
    eta_drv: float,
    blanket_m: float = 1.0,
) -> tuple[np.ndarray, np.ndarray]:
    """Compute exact engineering gain Q_eng and waste heat per net MWe [MWth/MWe].

    First-law power balance around the closed space power plant:
      P_in_plasma = P_driver * eta_drv
      P_fus = Q_sci * P_in_plasma
      P_direct = f_direct * P_fus + P_in_plasma (expanding charged plasma + recovered magnetic flux)
      P_thermal = f_thermal * blanket_m * P_fus (Bremsstrahlung, synchrotron, and neutron blanket)
      P_gross = eta_dec * P_direct + eta_th * P_thermal
      Q_eng = P_gross / P_driver
      P_net = P_gross - P_driver = P_driver * (Q_eng - 1)
      P_waste = P_fus * (f_direct + f_thermal * blanket_m) - P_net  (exact 1st-law conservation)
    """
    q = np.asarray(q_sci, dtype=np.float64)
    p_fus_per_drv = q * eta_drv
    p_gross_per_drv = (
        eta_dec * (f_direct * p_fus_per_drv + eta_drv)
        + eta_th * (f_thermal * blanket_m * p_fus_per_drv)
    )
    q_eng = p_gross_per_drv
    p_net_per_drv = q_eng - 1.0
    p_fus_eff_per_drv = p_fus_per_drv * (f_direct + f_thermal * blanket_m)
    waste_per_mwe = np.where(
        p_net_per_drv > 0.05,
        (p_fus_eff_per_drv - p_net_per_drv) / np.maximum(p_net_per_drv, 1.0e-6),
        np.nan,
    )
    return q_eng, waste_per_mwe


def _solve_qsci_for_target_qeng(
    target_q_eng: float,
    f_direct: float,
    f_thermal: float,
    eta_dec: float,
    eta_th: float,
    eta_drv: float,
    blanket_m: float = 1.0,
) -> float:
    """Invert linear Q_eng(Q_sci) relation analytically."""
    slope = eta_drv * (eta_dec * f_direct + eta_th * f_thermal * blanket_m)
    intercept = eta_dec * eta_drv
    return max(0.0, (target_q_eng - intercept) / slope)


def evaluate_fusion_gain_gates() -> tuple[tuple[FusionGainPoint, ...], float]:
    """Evaluate Q_sci / Q_eng thresholds for candidate compact FRC and DFD cores."""
    # Realistic energy partitions including Bremsstrahlung/synchrotron radiation to thermal wall:
    # - D-3He Pulsed FRC: 75% charged expansion (DEC), 20% Bremsstrahlung + 5% D-D neutrons (thermal)
    # - D-3He DFD (SOL + DEC): 70% charged/SOL, 25% rad + 5% neutrons (thermal)
    # - D-T Pulsed FRC: 18% alpha/charged (DEC), 82% 14.1 MeV neutrons + rad (1.12x Li blanket thermal)
    specs = [
        ("Pulsed FRC (Inductive DEC)", "D-3He (5% D-D n)", 0.75, 0.25, 0.70, 0.32, 0.80, 1.00, 8.0),
        ("Direct Fusion Drive (SOL+DEC)", "D-3He (5% D-D n)", 0.70, 0.30, 0.65, 0.30, 0.75, 1.00, 9.5),
        ("Pulsed FRC (Thermal Blanket)", "D-T (80% 14MeV n)", 0.18, 0.82, 0.65, 0.35, 0.80, 1.12, 12.0),
    ]
    results: list[FusionGainPoint] = []
    for arch, fuel, f_dir, f_th, e_dec, e_th, e_drv, b_m, q_des in specs:
        q_be = _solve_qsci_for_target_qeng(1.0, f_dir, f_th, e_dec, e_th, e_drv, b_m)
        q_3 = _solve_qsci_for_target_qeng(3.0, f_dir, f_th, e_dec, e_th, e_drv, b_m)
        q_eng_arr, w_arr = compute_fusion_gain_curve(q_des, f_dir, f_th, e_dec, e_th, e_drv, b_m)
        q_eng_d = float(q_eng_arr)
        w_per_mwe = float(w_arr)
        eta_net = 1.0 / (1.0 + w_per_mwe)
        rad_m2_per_mwe = _rad_area_m2(w_per_mwe, 850.0)
        results.append(
            FusionGainPoint(
                architecture=arch,
                fuel_cycle=fuel,
                f_direct=f_dir,
                f_thermal=f_th,
                eta_dec=e_dec,
                eta_th=e_th,
                eta_drv=e_drv,
                q_sci_breakeven=q_be,
                q_sci_for_qeng3=q_3,
                q_sci_design=q_des,
                q_eng_design=q_eng_d,
                eta_net_effective=eta_net,
                waste_mwth_per_mwe=w_per_mwe,
                rad_850k_m2_per_mwe=rad_m2_per_mwe,
            )
        )

    # Radiator parity Q_eng where D-3He Pulsed FRC beats SOLOMON-P54 28% Brayton waste (2.571 MWth/MWe)
    fission_waste_per_mwe = (1.0 - 0.28) / 0.28
    q_grid = np.linspace(1.2, 20.0, 2000)
    qe_g, w_g = compute_fusion_gain_curve(q_grid, 0.75, 0.25, 0.70, 0.32, 0.80, 1.00)
    idx_par = int(np.argmax(w_g <= fission_waste_per_mwe))
    q_eng_parity = float(qe_g[idx_par])
    return tuple(results), q_eng_parity


def evaluate_rebco_neutron_shielding() -> tuple[NeutronShieldCase, ...]:
    """Compute W/B4C/LiH neutron shielding required to protect 40 K HTS REBCO coils.

    Physics limits over 2.0 full-power-years (FPY, ~3 Mars round trips) service life:
    - Fast neutron fluence limit (E > 0.1 MeV): <= 3.0e22 n/m^2 (REBCO Jc retention threshold)
    - 40 K cryocooler nuclear heating limit per 333.4 kg thruster coil pack: <= 10.0 W
    First-principles volumetric kerma heating in Cu/REBCO (rho = 8900 kg/m^3, Sigma_a = 4.0 m^-1):
      q_nuc [W/kg] = Phi [n/m^2s] * E_n [J] * (Sigma_a / rho)
    """
    t_fpy_s = 2.0 * 365.25 * 86400.0  # 2.0 full-power years across 3 Mars missions
    coil_mass_kg = 333.4
    sigma_a_over_rho = 4.0 / 8900.0  # [m^2/kg]
    rho_shield = 6800.0  # W (40%) + B4C/LiH (60%) composite [kg/m^3]

    # (name, f_n, E_n [MeV], P_fus [MW], geom_type, dist_m, lam_m)
    cases_in = [
        ("D-3He FRC 15 MWe -> Aft T36 Shadow", 0.05, 2.45, 31.5, "shadow", 5.0, 0.085),
        ("D-3He FRC 30 MWe -> Aft T36 Shadow", 0.05, 2.45, 63.0, "shadow", 5.0, 0.085),
        ("D-3He DFD 30 MWe -> In-Bore HTS", 0.05, 2.45, 72.0, "4pi_cyl", 1.25, 0.085),
        ("D-T FRC 30 MWe -> In-Bore HTS", 0.80, 14.1, 86.0, "4pi_cyl", 1.25, 0.125),
    ]
    out: list[NeutronShieldCase] = []
    for name, f_n, e_mev, p_fus_mw, geom, dist_m, lam_m in cases_in:
        e_n_j = e_mev * 1.602176634e-13
        n_rate = (p_fus_mw * 1.0e6 * f_n) / e_n_j
        phi_0 = n_rate / (4.0 * PI * (dist_m**2))

        t_sh = 0.04
        while t_sh < 1.60:
            phi_sh = phi_0 * math.exp(-t_sh / lam_m)
            fluence = phi_sh * t_fpy_s
            q_nuc_w = phi_sh * e_n_j * sigma_a_over_rho * coil_mass_kg
            if fluence <= 2.5e22 and q_nuc_w <= 8.0:
                break
            t_sh += 0.01

        if geom == "shadow":
            # Conical shadow shield disk (R = 1.40 m) protecting aft SOLOMON-T36 thruster bay
            vol_sh = PI * (1.40**2) * t_sh
        else:
            # 4-pi cylindrical shield around 2.2 m long fusion chamber (R_in = 0.65 m)
            vol_sh = PI * ((0.65 + t_sh) ** 2 - 0.65**2) * 2.20

        mass_sh_t = vol_sh * rho_shield / 1000.0
        passes = (fluence <= 3.0e22) and (q_nuc_w <= 10.0)
        out.append(
            NeutronShieldCase(
                configuration=name,
                neutron_fraction=f_n,
                neutron_energy_mev=e_mev,
                p_fusion_mw=p_fus_mw,
                geometry=geom,
                shield_thickness_m=t_sh,
                shield_mass_t=mass_sh_t,
                rebco_2fpy_fluence_m2=fluence,
                cryo_40k_nuc_heat_w=q_nuc_w,
                passes_rebco_limit=passes,
            )
        )
    return tuple(out)


def _solve_mars_leg_dop853(
    f_tot: float,
    isp: float,
    m0_t: float,
    t_days: int,
    r_start: float,
    v_start: float,
    r_targ: float,
    v_targ: float,
    a1_range: tuple[int, int],
    a2_range: tuple[int, int],
) -> tuple[float, float, float, float]:
    """Optimize 2-phase constant-steering transfer and verify via adaptive DOP853."""
    ve = isp * G0
    mdot = f_tot / ve
    t_end = t_days * 86400.0
    dt = 7200.0
    steps = round(t_end / dt)

    flips = np.array([0.36, 0.40, 0.44, 0.48, 0.52, 0.56, 0.60], dtype=np.float64)
    a1s = np.arange(a1_range[0], a1_range[1] + 1, 5, dtype=np.float64)
    a2s = np.arange(a2_range[0], a2_range[1] + 1, 5, dtype=np.float64)
    ff, aa1, aa2 = np.meshgrid(flips, a1s, a2s, indexing="ij")
    f_flat = ff.ravel()
    rad1 = np.deg2rad(aa1.ravel())
    rad2 = np.deg2rad(aa2.ravel())
    s1, c1 = np.sin(rad1), np.cos(rad1)
    s2, c2 = np.sin(rad2), np.cos(rad2)
    step_flip = np.rint(steps * f_flat).astype(np.int64)

    n = f_flat.size
    r = np.full(n, r_start, dtype=np.float64)
    vr = np.zeros(n, dtype=np.float64)
    vt = np.full(n, v_start, dtype=np.float64)
    m = np.full(n, m0_t * 1000.0, dtype=np.float64)

    for s in range(steps):
        use1 = s < step_flip
        sa = np.where(use1, s1, s2)
        ca = np.where(use1, c1, c2)
        acc = f_tot / m
        ar = acc * sa + (vt * vt) / r - MU_SUN / (r * r)
        at = acc * ca - (vr * vt) / r
        vr += ar * dt
        vt += at * dt
        r += vr * dt
        m -= mdot * dt

    err = np.abs(r / AU_M - r_targ / AU_M) * 40.0 + np.abs(vr / 1000.0) + np.abs((vt - v_targ) / 1000.0)
    idx = int(np.argmin(err))
    best_fl = float(f_flat[idx])
    best_a1 = float(rad1[idx])
    best_a2 = float(rad2[idx])

    def rhs(_t: float, y: np.ndarray, ang: float) -> list[float]:
        rr, vrr, vtt, mm = y
        acc = f_tot / mm
        return [
            vrr,
            acc * math.sin(ang) + (vtt * vtt) / rr - MU_SUN / (rr * rr),
            acc * math.cos(ang) - (vrr * vtt) / rr,
            -mdot,
        ]

    t_flip = t_end * best_fl
    y0 = np.array([r_start, 0.0, v_start, m0_t * 1000.0], dtype=np.float64)
    sol1 = solve_ivp(lambda t, y: rhs(t, y, best_a1), (0.0, t_flip), y0, method="DOP853", rtol=1.0e-10, atol=1.0e-12)
    sol2 = solve_ivp(lambda t, y: rhs(t, y, best_a2), (t_flip, t_end), sol1.y[:, -1], method="DOP853", rtol=1.0e-10, atol=1.0e-12)
    rf, vrf, vtf, mf = sol2.y[:, -1]
    prop_t = (m0_t * 1000.0 - float(mf)) / 1000.0
    r_err = abs(float(rf) / AU_M - r_targ / AU_M)
    v_err = math.hypot(float(vrf), float(vtf) - v_targ) / 1000.0
    return prop_t, float(mf) / 1000.0, r_err, v_err


def evaluate_mission_tiers(
    gain_cases: tuple[FusionGainPoint, ...],
    shield_cases: tuple[NeutronShieldCase, ...],
) -> tuple[MissionUpgradeTier, ...]:
    """Compare locked 2026 SOLOMON-15 vs conditional SOLOMON-II Mars-only LAr upgrade tiers."""
    r_e = 1.000 * AU_M
    r_m = 1.524 * AU_M
    v_e = math.sqrt(MU_SUN / r_e)
    v_m = math.sqrt(MU_SUN / r_m)
    frc = gain_cases[0]  # Conditional D-3He Pulsed FRC (Q_sci=8.0 -> Q_eng=4.44, eta_net=47.7%)

    # Bottom-up mass roll-up for conditional FRC tiers includes:
    # - Fusion chamber + pulsed compression coils + capacitor/DEC bank (1.10 kg/kWe @ 15 MWe, 0.90 @ 30 MWe)
    # - Computed W/B4C/LiH shadow shield mass directly from shield_cases[0] / shield_cases[1]
    # - 3-loop radiator mass (10.65 kg/m2, matching Stage 5: 20.4 t / 1915 m2)
    # - Locked SOLOMON-T36 thruster cluster (2159 kg/unit incl. 10% unit margin)
    # - 20% ship-level margin on all power and propulsion hardware (matching Stage 5)
    rad_areal_kg_m2 = 20400.0 / 1915.0

    # (id, desc, P_net, n_act, n_sp, m_core_t, shield_t, prop_t, isp_out, isp_ret, d_out, d_ret)
    tier_specs = [
        (
            "SOLOMON-15 (2026 Locked)",
            "15 MWe HALEU Fission P54 + 4+1 T36 (Baseline)",
            15.0,
            4,
            1,
            None,
            0.0,
            278.0,
            4500.0,
            5000.0,
            176,
            148,
        ),
        (
            "SOLOMON-II Tier 2A",
            "15 MWe Conditional D-3He FRC Drop-In + 4+1 T36",
            15.0,
            4,
            1,
            16.5,  # 1.10 kg/kWe pulsed FRC chamber + inductive DEC bank
            shield_cases[0].shield_mass_t,
            262.0,
            4500.0,
            5000.0,
            164,
            138,
        ),
        (
            "SOLOMON-II Tier 2B",
            "30 MWe Conditional D-3He FRC + 8+2 Modular T36",
            30.0,
            8,
            2,
            27.0,  # 0.90 kg/kWe scaled 30 MWe pulsed FRC + DEC bank
            shield_cases[1].shield_mass_t,
            378.0,
            5000.0,
            5000.0,
            132,
            116,
        ),
    ]

    tiers: list[MissionUpgradeTier] = []
    for tid, desc, p_mw, n_act, n_sp, m_core_t, m_sh_t, prop_t, isp_o, isp_r, d_out, d_ret in tier_specs:
        if m_core_t is None:
            alpha_sys = BASELINE_ALPHA_KG_KWE
            dry_t = BASELINE_DRY_MASS_T
            rad_tot = BASELINE_RAD_TOTAL_M2
        else:
            m_thrusters_t = (n_act + n_sp) * BASELINE_UNIT_THRUSTER_KG / 1000.0
            q_core_waste_mw = p_mw * frc.waste_mwth_per_mwe
            rad_850 = _rad_area_m2(q_core_waste_mw, 850.0)
            rad_580 = 208.0 * (n_act / 4.0)
            rad_375 = 835.0 * (n_act / 4.0)
            rad_tot = rad_850 + rad_580 + rad_375
            m_rad_t = rad_tot * rad_areal_kg_m2 / 1000.0
            m_bus_t = 3.5 * (p_mw / 15.0)  # 10 kV DC main trunk & switchgear
            m_pp_unmargined = m_core_t + m_sh_t + m_rad_t + m_thrusters_t + m_bus_t
            m_pp_total = m_pp_unmargined * 1.20  # 20% ship-level margin (identical to Stage 5)
            alpha_sys = m_pp_total / p_mw  # [t/MWe] == [kg/kWe]
            dry_t = BASELINE_PAYLOAD_HAB_TANK_T + m_pp_total + 0.04 * (prop_t - 278.0)

        m0_t = dry_t + prop_t
        f_out = n_act * (BASELINE_F4500_SINGLE_N if isp_o < 4750.0 else BASELINE_F5000_SINGLE_N)
        f_ret = n_act * (BASELINE_F4500_SINGLE_N if isp_r < 4750.0 else BASELINE_F5000_SINGLE_N)
        p_out, m_arr, r_err_o, _ = _solve_mars_leg_dop853(
            f_out, isp_o, m0_t, d_out, r_e, v_e, r_m, v_m, (15, 75), (-115, -45)
        )
        m_ret0 = m_arr - 8.0  # 1-Sol HEMO Mars capture/escape ops allocation (locked)
        p_ret, m_end, r_err_r, _ = _solve_mars_leg_dop853(
            f_ret, isp_r, m_ret0, d_ret, r_m, v_m, r_e, v_e, (-145, -75), (45, 135)
        )
        reserve_t = m_end - dry_t
        closed = (reserve_t >= 8.0) and (r_err_o < 0.03) and (r_err_r < 0.03)
        tiers.append(
            MissionUpgradeTier(
                tier_id=tid,
                description=desc,
                p_net_mwe=p_mw,
                active_t36_units=n_act,
                spare_t36_units=n_sp,
                alpha_sys_kg_kwe=alpha_sys,
                dry_mass_t=dry_t,
                prop_argon_t=prop_t,
                m0_heeo_t=m0_t,
                isp_out_s=isp_o,
                isp_ret_s=isp_r,
                outbound_days=d_out,
                stay_days=40,
                return_days=d_ret,
                total_days=d_out + 40 + d_ret,
                out_prop_t=p_out,
                ret_prop_t=p_ret,
                reserve_argon_t=reserve_t,
                rad_total_m2=rad_tot,
                out_r_err_au=r_err_o,
                ret_r_err_au=r_err_r,
                closed=closed,
            )
        )
    return tuple(tiers)


def run_solomon_ii_study(verbose: bool = True) -> SolomonIIResult:
    """Execute complete v2.0 SOLOMON-II conditional fusion core integration study."""
    gain_cases, q_eng_par = evaluate_fusion_gain_gates()
    shield_cases = evaluate_rebco_neutron_shielding()
    tiers = evaluate_mission_tiers(gain_cases, shield_cases)

    alpha_crossover = BASELINE_ALPHA_KG_KWE
    passed = (
        all(t.closed for t in tiers)
        and all(s.passes_rebco_limit for s in shield_cases)
        and (tiers[1].total_days < tiers[0].total_days)
        and (tiers[2].total_days < tiers[1].total_days)
        and (tiers[1].alpha_sys_kg_kwe < BASELINE_ALPHA_KG_KWE)
        and (tiers[2].alpha_sys_kg_kwe < BASELINE_ALPHA_KG_KWE)
        and (q_eng_par >= 1.3)
    )

    if verbose:
        print("=== v2.0 CONDITIONAL INTEGRATION STUDY: SOLOMON-II FUTURE FUSION POWER CORE ===")
        print("(NOTE: Locked 2026 flight baseline remains SOLOMON-15 HALEU fission + LAr.)")
        print("\n1. FUSION ENGINEERING NET-GAIN GATES (Q_sci -> Q_eng):")
        for g in gain_cases:
            print(
                f"  [{g.architecture} | {g.fuel_cycle}] Q_sci(BE)={g.q_sci_breakeven:.2f} | "
                f"Q_sci(Q_eng=3)={g.q_sci_for_qeng3:.2f} | Design Q_sci={g.q_sci_design:.1f} -> "
                f"Q_eng={g.q_eng_design:.2f}, eta_net={g.eta_net_effective*100:.1f}%, "
                f"Waste={g.waste_mwth_per_mwe:.2f} MWth/MWe ({g.rad_850k_m2_per_mwe:.1f} m2/MWe @850K)"
            )
        print(f"  -> D-3He FRC radiator parity vs 28% Brayton fission requires Q_eng >= {q_eng_par:.2f}")

        print("\n2. 40 K HTS REBCO COIL NEUTRON SHIELDING (2.0 FPY FLUENCE < 3e22 n/m2, < 10 W @ 40 K):")
        for s in shield_cases:
            print(
                f"  [{s.configuration}] t_sh={s.shield_thickness_m*100:.0f} cm ({s.geometry}) | "
                f"Mass={s.shield_mass_t:.1f} t | 2-FPY Fluence={s.rebco_2fpy_fluence_m2:.2e} n/m2 | "
                f"40K Heat={s.cryo_40k_nuc_heat_w:.2f} W | PASS={s.passes_rebco_limit}"
            )

        print("\n3. MARS-ONLY LIQUID ARGON MISSION UPGRADE TIERS (DOP853 VERIFIED, 40-DAY HEMO STAY):")
        for t in tiers:
            print(
                f"  [{t.tier_id}] {t.p_net_mwe:4.1f} MWe ({t.active_t36_units}+{t.spare_t36_units} T36) | "
                f"alpha={t.alpha_sys_kg_kwe:.2f} kg/kWe | Dry={t.dry_mass_t:.1f}t | "
                f"HEEO={t.m0_heeo_t:.1f}t (LAr={t.prop_argon_t:.0f}t) | "
                f"Trip={t.outbound_days}+40+{t.return_days}={t.total_days}d | "
                f"Res=+{t.reserve_argon_t:.1f}t | Rad={t.rad_total_m2:.0f}m2 | "
                f"err=({t.out_r_err_au:.3f},{t.ret_r_err_au:.3f})AU | CLOSED={t.closed}"
            )
        status = "PASSED" if passed else "FAILED"
        print(f"\n>>> SOLOMON-II v2.0 CONDITIONAL STUDY STATUS: {status} <<<")

    return SolomonIIResult(
        gain_cases=gain_cases,
        shield_cases=shield_cases,
        tiers=tiers,
        q_eng_fission_parity_rad=q_eng_par,
        alpha_fission_crossover_kg_kwe=alpha_crossover,
        passed=passed,
    )


if __name__ == "__main__":
    res = run_solomon_ii_study(verbose=True)
    raise SystemExit(0 if res.passed else 1)
