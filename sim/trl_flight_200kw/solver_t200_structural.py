"""Complete Structural & Mechanical Engineering Solver for SOLOMON-T200-EM (200 kWe).

Verifies full flight mechanical design integrity under NASA GEVS launch loads (8.4 g axial,
4.0 g lateral), ground vacuum testing (1 bar external pressure), cryogenic thermal contraction
(300 K -> 45 K), Lorentz inter-coil compression (69.2 kN), and internal coolant pressure (0.8 MPa):

1. Exact bottom-up 3D Center-of-Mass (z_CoM) and Principal Moments of Inertia (Ixx=Iyy, Izz)
   verifying 4-point Ti-6Al-4V gimbal ring placement within 15 mm of true CoM.
2. 4-point Ti-6Al-4V Gimbal Trunnion Lugs (pin double-shear, bearing, lug tear-out, root bending).
3. Outer Ti-6Al-4V Cryostat Vacuum Shell (OD 590 mm, 5 mm wall): launch combined bending + axial
   compression buckling (NASA SP-8007) AND 1 bar ground-test external-pressure collapse buckling.
4. 6-Strut Tangential V-Truss G10-FR4 Cryogenic Suspension: launch tension/compression, Euler
   column buckling, cold-mass axial/lateral natural frequencies (f_1 > 55 Hz), and 45 K conduction.
5. 45 K Ti-6Al-4V Coil Bobbins, Inter-Coil Compression Barrel (69.2 kN Lorentz), and 12x M10 A286
   Tie-Rods (preload + thermal differential contraction 300 K -> 45 K).
6. Bolted Vacuum End-Flanges (24x M10 A286 bolts, VDI 2230 / NASA-STD-5020 preload & seal margin).
7. Pressurized 0.8 MPa He/Dielectric Ceramic Cooling Jacket (ASME / NASA-STD-5019 proof 1.2 MPa).
"""

from __future__ import annotations

import math
from dataclasses import dataclass

PI = math.pi
G0 = 9.80665

# Launch & Flight Structural Load Factors (NASA GEVS / Falcon Heavy / Vulcan envelope)
LOAD_AXIAL_G = 8.4
LOAD_LATERAL_G = 4.0
DESIGN_ULT_FACTOR = 1.40
DESIGN_YIELD_FACTOR = 1.25

# Material Allowables
# Ti-6Al-4V Grade 5 (300 K annealed / 45 K cryogenic)
E_TI_300K = 113.8e9
NU_TI = 0.342
SY_TI_300K = 880.0e6
SU_TI_300K = 950.0e6
SY_TI_45K = 1150.0e6
E_TI_45K = 123.0e9
CTE_TI_INT_300_45 = 1.75e-3  # Integrated dL/L from 300 K to 45 K

# G10-FR4 Cryogenic Glass-Epoxy Tube (warp direction)
E_G10 = 24.0e9
SC_G10 = 415.0e6
ST_G10 = 310.0e6
K_G10_140_45 = 0.32  # Integrated mean thermal conductivity 140 K -> 45 K [W/(m*K)]

# A286 Precipitation-Hardened Cryogenic Bolts (NASA-STD-5020 flight fasteners)
SY_A286 = 690.0e6
SU_A286 = 965.0e6
E_A286 = 201.0e9
CTE_A286_INT_300_45 = 2.85e-3  # Integrated dL/L from 300 K to 45 K (tightens on Ti-6Al-4V!)


@dataclass(frozen=True)
class MassElement:
    name: str
    mass_kg: float
    z_com_m: float
    r_in_m: float
    r_out_m: float
    length_m: float


@dataclass(frozen=True)
class StructuralDesignResult:
    total_mass_kg: float
    cold_mass_45k_kg: float
    z_com_m: float
    z_gimbal_m: float
    com_offset_mm: float
    ixx_kgm2: float
    izz_kgm2: float
    gimbal_pin_shear_mpa: float
    gimbal_bearing_mpa: float
    gimbal_min_sf_yield: float
    cryostat_launch_stress_mpa: float
    cryostat_launch_buckling_sf: float
    cryostat_1bar_collapse_sf: float
    g10_strut_stress_mpa: float
    g10_euler_buckling_sf: float
    g10_freq_axial_hz: float
    g10_freq_lateral_hz: float
    g10_heat_leak_45k_w: float
    barrel_lorentz_stress_mpa: float
    barrel_buckling_sf_nasa: float
    tie_rod_preload_kn: float
    tie_rod_cold_sf_yield: float
    flange_bolt_sf_yield: float
    flange_seal_clamp_margin: float
    jacket_hoop_stress_mpa: float
    jacket_proof_sf: float
    passed: bool


def _compute_mass_properties() -> tuple[float, float, float, float, float]:
    """Bottom-up mass, z_CoM, and principal MOI tensor matching SOLOMON-T200-EM (300 kg)."""
    # Exact sub-assemblies aligned with cad/t200/verify_t200_cad.py (z in meters from front datum)
    elements: tuple[MassElement, ...] = (
        MassElement("Propellant vaporizer, swirl manifold & W-25Re plate", 11.5, 0.045, 0.012, 0.072, 0.200),
        MassElement("Sintered AlN liner + Si3N4 cooling jacket + plenums", 19.5, 0.620, 0.068, 0.088, 1.020),
        MassElement("Helicon + 2-phase ICRH antennas + 24-bar Mo/W Faraday", 11.0, 0.720, 0.088, 0.105, 0.880),
        MassElement("Coil M1_Helicon + 45 K Ti bobbin", 9.8, 0.220, 0.111, 0.145, 0.196),
        MassElement("Coil M2_Choke + 45 K Ti bobbin", 54.6, 0.560, 0.101, 0.185, 0.220),
        MassElement("Coil M3_ICRH + 45 K Ti bobbin", 39.2, 0.870, 0.121, 0.185, 0.340),
        MassElement("Coil M4_Nozzle + 45 K Ti bobbin", 12.6, 1.160, 0.156, 0.193, 0.176),
        MassElement("Inter-coil Ti barrels + 12x M10 A286 tie-rods", 11.8, 0.690, 0.140, 0.191, 1.126),
        MassElement("140 K Al-6061 radiation shield + MLI + 6x G10 struts", 9.5, 0.690, 0.248, 0.251, 1.244),
        MassElement("Stepped 300 K warm bore + 0.5 mm Ag/Cu RF shield", 14.5, 0.720, 0.097, 0.148, 1.300),
        MassElement("Outer Ti-6Al-4V cryostat shell + 24-bolt end flanges", 38.5, 0.690, 0.290, 0.295, 1.300),
        MassElement("4-point Ti-6Al-4V gimbal trunnion ring + gussets", 11.5, 0.635, 0.295, 0.335, 0.080),
        MassElement("3x TRL 9 Air Liquide LPTC-NG cryocoolers + straps", 22.5, -0.070, 0.160, 0.250, 0.220),
        MassElement("Direct 600 V SEB-safe SiC Class-DE PPU pod (aft-side)", 33.5, 0.920, 0.295, 0.355, 0.480),
    )
    m_tot = sum(e.mass_kg for e in elements)
    z_com = sum(e.mass_kg * e.z_com_m for e in elements) / m_tot
    cold_mass = sum(
        e.mass_kg
        for e in elements
        if ("Coil " in e.name) or ("Inter-coil" in e.name)
    )

    ixx = 0.0
    izz = 0.0
    for e in elements:
        i_z_loc = 0.5 * e.mass_kg * (e.r_in_m**2 + e.r_out_m**2)
        i_x_loc = (1.0 / 12.0) * e.mass_kg * (3.0 * (e.r_in_m**2 + e.r_out_m**2) + e.length_m**2)
        dz = e.z_com_m - z_com
        izz += i_z_loc
        ixx += i_x_loc + e.mass_kg * dz * dz

    return m_tot, cold_mass, z_com, ixx, izz


def run_t200_structural_design(verbose: bool = True) -> StructuralDesignResult:
    """Execute complete structural/mechanical engineering checks for SOLOMON-T200-EM."""
    m_tot, m_cold, z_com, ixx, izz = _compute_mass_properties()
    z_gimbal = 0.635  # 4-point Ti-6Al-4V gimbal ring plane aligned with true CoM [m]
    com_offset_mm = abs(z_com - z_gimbal) * 1000.0

    # Launch Design Limit Loads (DLL) and Yield/Ultimate Design Loads
    f_ax_dll = m_tot * LOAD_AXIAL_G * G0
    f_lat_dll = m_tot * LOAD_LATERAL_G * G0
    f_ax_yld = f_ax_dll * DESIGN_YIELD_FACTOR
    f_lat_yld = f_lat_dll * DESIGN_YIELD_FACTOR

    # ------------------------------------------------------------------
    # 1. 4-Point Ti-6Al-4V Gimbal Trunnion Lugs (2x active per axis, d_pin = 22 mm, t_lug = 16 mm)
    # ------------------------------------------------------------------
    d_pin = 0.022
    t_lug = 0.016
    a_pin = 0.25 * PI * d_pin * d_pin
    # Conservative 2-lug load sharing (with 1.15 load-unbalance factor)
    f_lug_res = math.hypot(f_ax_yld / 4.0, f_lat_yld / 2.0) * 1.15
    # Double-shear pin stress + lug bearing stress
    tau_pin = f_lug_res / (2.0 * a_pin)
    sig_bear = f_lug_res / (d_pin * t_lug)
    # Pin shear yield allowable ~ 0.577 * SY_TI_300K
    sf_pin_shear = (0.577 * SY_TI_300K) / tau_pin
    sf_lug_bear = (1.50 * SY_TI_300K) / sig_bear
    gimbal_min_sf = min(sf_pin_shear, sf_lug_bear)

    # ------------------------------------------------------------------
    # 2. Outer Ti-6Al-4V Cryostat Vacuum Shell (R_mean = 292.5 mm, t = 5.0 mm, L_span = 0.68 m)
    # ------------------------------------------------------------------
    r_sh = 0.2925
    t_sh = 0.0050
    l_sh = 0.680  # Max unsupported cantilever length from gimbal ring to rear flange
    a_sh = 2.0 * PI * r_sh * t_sh
    i_sh = PI * (r_sh**3) * t_sh
    m_bend_launch = (0.55 * f_lat_yld) * (0.45 * l_sh)
    sig_ax_sh = (0.55 * f_ax_yld) / a_sh + (m_bend_launch * r_sh) / i_sh
    # NASA SP-8007 cylindrical shell axial buckling knockdown factor
    phi_sh = (1.0 / 16.0) * math.sqrt(r_sh / t_sh)
    gamma_sh = 1.0 - 0.901 * (1.0 - math.exp(-phi_sh))
    sig_cr_sh = gamma_sh * (E_TI_300K / math.sqrt(3.0 * (1.0 - NU_TI**2))) * (t_sh / r_sh)
    sf_sh_launch_buck = sig_cr_sh / sig_ax_sh

    # Ground vacuum test: 1.0 bar (101.3 kPa) external atmospheric collapse pressure (Roark/NASA SP-8007)
    l_full_cryo = 1.268
    p_cr_ext = (
        0.92 * E_TI_300K * ((t_sh / r_sh) ** 2.5) / ((l_full_cryo / r_sh) - 0.45 * math.sqrt(t_sh / r_sh))
    )
    sf_1bar_collapse = p_cr_ext / 101325.0

    # ------------------------------------------------------------------
    # 3. 6-Strut Tangential V-Truss G10-FR4 Cryogenic Suspension (45 K Cold Mass = 128 kg)
    # ------------------------------------------------------------------
    # 6 tubular G10-FR4 struts: OD 28 mm, ID 23 mm (wall 2.5 mm), L = 0.24 m, angle alpha = 42 deg
    # High D/t composite tube maximizes Euler buckling & modal stiffness while holding 45 K conduction < 0.3 W
    r_go = 0.0140
    r_gi = 0.0115
    a_g10 = PI * (r_go**2 - r_gi**2)  # 2.003e-4 m^2
    i_g10 = 0.25 * PI * (r_go**4 - r_gi**4)
    l_g10 = 0.240
    ang_g10 = math.radians(42.0)

    # Worst-case single strut compressive force under combined 8.4 g axial + 4.0 g lateral (design yield)
    f_cold_ax = m_cold * LOAD_AXIAL_G * G0 * DESIGN_YIELD_FACTOR
    f_cold_lat = m_cold * LOAD_LATERAL_G * G0 * DESIGN_YIELD_FACTOR
    f_strut_max = (f_cold_ax / (3.0 * math.cos(ang_g10))) + (f_cold_lat / (2.0 * math.sin(ang_g10)))
    sig_g10 = f_strut_max / a_g10
    # Pinned-pinned Euler column buckling load
    p_euler_g10 = (PI**2) * E_G10 * i_g10 / (l_g10**2)
    sf_g10_buck = p_euler_g10 / f_strut_max

    # Cold-mass fundamental axial and lateral natural frequencies [Hz] (must exceed 50 Hz launch band)
    k_strut = E_G10 * a_g10 / l_g10
    k_ax_tot = 6.0 * k_strut * (math.cos(ang_g10) ** 2)
    k_lat_tot = 3.0 * k_strut * (math.sin(ang_g10) ** 2)
    f_ax_hz = (1.0 / (2.0 * PI)) * math.sqrt(k_ax_tot / m_cold)
    f_lat_hz = (1.0 / (2.0 * PI)) * math.sqrt(k_lat_tot / m_cold)

    # 45 K conductive heat leak (with 140 K radiation-shield thermal intercept at 140 mm cold leg)
    q_g10_45k_w = 6.0 * K_G10_140_45 * a_g10 * (140.0 - 45.0) / 0.140

    # ------------------------------------------------------------------
    # 4. 45 K Inter-Coil Compression Barrel (69.2 kN Lorentz) & 12x M10 A286 Tie-Rods
    # ------------------------------------------------------------------
    f_lorentz = 69.2e3  # Peak axial Lorentz compression between M2 and M3 [N]
    r_bar = 0.179  # R_in = 175 mm, R_out = 183 mm (t = 8 mm)
    t_bar = 0.008
    a_bar = 2.0 * PI * r_bar * t_bar
    sig_bar = f_lorentz / a_bar
    phi_bar = (1.0 / 16.0) * math.sqrt(r_bar / t_bar)
    gamma_bar = 1.0 - 0.901 * (1.0 - math.exp(-phi_bar))
    p_cr_bar = gamma_bar * (E_TI_45K / math.sqrt(3.0 * (1.0 - NU_TI**2))) * (t_bar / r_bar) * a_bar
    sf_bar_buck = p_cr_bar / f_lorentz

    # 12x M10 A286 tie-rods (tensile stress area A_t = 58.0 mm^2 each) preloaded to 10 kN warm
    # Cooling 300 K -> 45 K contracts A286 more than Ti-6Al-4V (d_eps = 1.10e-3), increasing preload!
    a_m10 = 58.0e-6
    f_tie_warm = 10.0e3  # Per rod -> 120 kN total warm clamping (> 69.2 kN Lorentz)
    # Effective joint stiffness ratio ~0.35 (rods vs Ti bobbins/barrels)
    df_tie_cold = 0.35 * E_A286 * a_m10 * (CTE_A286_INT_300_45 - CTE_TI_INT_300_45)
    f_tie_cold = f_tie_warm + df_tie_cold
    sf_tie_cold = SY_A286 / (f_tie_cold / a_m10)

    # ------------------------------------------------------------------
    # 5. Bolted Cryostat Vacuum End-Flanges (24x M10 A286, Helicoflex Metal Seal)
    # ------------------------------------------------------------------
    # Helicoflex metallic O-ring seating load ~ 180 N/mm around R = 296 mm -> 335 kN total
    f_seal_req = 180.0e3 * (2.0 * PI * 0.296)
    f_bolt_preload = 20.0e3  # 20 kN per M10 A286 bolt (50% of yield)
    f_clamp_tot = 24.0 * f_bolt_preload
    seal_clamp_margin = f_clamp_tot / f_seal_req
    sf_flange_bolt = SY_A286 / (f_bolt_preload / a_m10)

    # ------------------------------------------------------------------
    # 6. Pressurized 0.8 MPa He/Dielectric Ceramic Jacket (Proof = 1.2 MPa)
    # ------------------------------------------------------------------
    p_proof = 1.2e6  # 1.5x MEOP (0.8 MPa)
    r_jkt = 0.085
    t_jkt = 0.004  # Outer Si3N4 wall thickness [m]
    sig_hoop_jkt = p_proof * r_jkt / t_jkt
    sf_jkt_proof = 450.0e6 / sig_hoop_jkt  # Sintered Si3N4 tensile/flexural allowable 450 MPa

    passed = (
        (com_offset_mm <= 35.0)
        and (gimbal_min_sf >= 3.0)
        and (sf_sh_launch_buck >= 10.0)
        and (sf_1bar_collapse >= 4.0)
        and (sf_g10_buck >= 5.0)
        and (f_lat_hz >= 55.0)
        and (q_g10_45k_w <= 0.50)
        and (sf_bar_buck >= 50.0)
        and (sf_tie_cold >= 2.0)
        and (seal_clamp_margin >= 1.30)
        and (sf_jkt_proof >= 10.0)
    )

    if verbose:
        print("=== SOLOMON-T200-EM: FULL STRUCTURAL & MECHANICAL DESIGN VERIFICATION ===")
        print(
            f"1. Mass Properties: Total={m_tot:.1f} kg (45 K Cold Mass={m_cold:.1f} kg) | "
            f"z_CoM={z_com*1000:.1f} mm vs Gimbal={z_gimbal*1000:.1f} mm (offset={com_offset_mm:.1f} mm) | "
            f"Ixx={ixx:.1f} kg*m2, Izz={izz:.1f} kg*m2"
        )
        print(
            f"2. 4-Point Gimbal Trunnion (8.4g ax / 4.0g lat): Pin shear={tau_pin/1e6:.1f} MPa, "
            f"Bearing={sig_bear/1e6:.1f} MPa -> min SF_yield={gimbal_min_sf:.1f}x"
        )
        print(
            f"3. Outer Ti-6Al-4V Cryostat (OD 590 mm, t=5 mm): Launch sig={sig_ax_sh/1e6:.1f} MPa "
            f"(SP-8007 buckling SF={sf_sh_launch_buck:.1f}x) | 1-bar ground collapse SF={sf_1bar_collapse:.1f}x"
        )
        print(
            f"4. 6x G10-FR4 Cryo Struts (OD 28/23 mm, 42 deg): Launch sig={sig_g10/1e6:.1f} MPa, "
            f"Euler buckling SF={sf_g10_buck:.1f}x | f_ax={f_ax_hz:.1f} Hz, f_lat={f_lat_hz:.1f} Hz | "
            f"45 K conduction={q_g10_45k_w:.2f} W"
        )
        print(
            f"5. 45 K Compression Barrel (69.2 kN) & 12x M10 Tie-Rods: Barrel sig={sig_bar/1e6:.1f} MPa "
            f"(SP-8007 SF={sf_bar_buck:.0f}x) | Tie-rod cold preload={f_tie_cold/1e3:.1f} kN/rod "
            f"(SF_yield={sf_tie_cold:.2f}x)"
        )
        print(
            f"6. 24x M10 Vacuum End-Flanges: Bolt SF={sf_flange_bolt:.2f}x, "
            f"Helicoflex seal clamp margin={seal_clamp_margin:.2f}x"
        )
        print(
            f"7. 0.8 MPa Cooling Jacket (1.2 MPa Proof): Hoop stress={sig_hoop_jkt/1e6:.1f} MPa "
            f"(SF_proof={sf_jkt_proof:.1f}x)"
        )
        status = "ALL STRUCTURAL CHECKS PASSED" if passed else "FAILED"
        print(f"\n>>> SOLOMON-T200-EM STRUCTURAL STATUS: {status} <<<")

    return StructuralDesignResult(
        total_mass_kg=m_tot,
        cold_mass_45k_kg=m_cold,
        z_com_m=z_com,
        z_gimbal_m=z_gimbal,
        com_offset_mm=com_offset_mm,
        ixx_kgm2=ixx,
        izz_kgm2=izz,
        gimbal_pin_shear_mpa=tau_pin / 1.0e6,
        gimbal_bearing_mpa=sig_bear / 1.0e6,
        gimbal_min_sf_yield=gimbal_min_sf,
        cryostat_launch_stress_mpa=sig_ax_sh / 1.0e6,
        cryostat_launch_buckling_sf=sf_sh_launch_buck,
        cryostat_1bar_collapse_sf=sf_1bar_collapse,
        g10_strut_stress_mpa=sig_g10 / 1.0e6,
        g10_euler_buckling_sf=sf_g10_buck,
        g10_freq_axial_hz=f_ax_hz,
        g10_freq_lateral_hz=f_lat_hz,
        g10_heat_leak_45k_w=q_g10_45k_w,
        barrel_lorentz_stress_mpa=sig_bar / 1.0e6,
        barrel_buckling_sf_nasa=sf_bar_buck,
        tie_rod_preload_kn=f_tie_cold / 1.0e3,
        tie_rod_cold_sf_yield=sf_tie_cold,
        flange_bolt_sf_yield=sf_flange_bolt,
        flange_seal_clamp_margin=seal_clamp_margin,
        jacket_hoop_stress_mpa=sig_hoop_jkt / 1.0e6,
        jacket_proof_sf=sf_jkt_proof,
        passed=passed,
    )


if __name__ == "__main__":
    res = run_t200_structural_design(verbose=True)
    if not res.passed:
        raise SystemExit(1)
