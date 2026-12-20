"""v1.0 Subscale University Benchtop Testbed (SOLOMON-T36-LAB, 1 to 5 kW, 3.0 kW Nominal).

Verifies a buildable university vacuum-chamber demonstrator scaling the SOLOMON-T36 upstream
magnetic choke + monotonic magnetic beach + open magnetic nozzle topology to conventional
water-cooled OFHC copper coils and a commercial 1200 V SiC MOSFET Class-DE RF driver.

Verified subsystems:
1. Exact finite-solenoid Biot-Savart Bz(z) for 3 water-cooled copper coils (L1, L2, L3)
2. Coil thermal resistance, DC supply voltage/current, and chilled-water temperature rise
3. Helicon wave dispersion and antenna wavelength matching at 13.56 MHz ISM band (SiC Class-DE)
4. 1D plasma/nozzle performance (thrust 30-60 mN, Isp ~1400 s, measurable on pendulum stand)
5. University vacuum chamber pumping speed and Ar+ charge-exchange mean free path audit
"""

import math
from dataclasses import dataclass

import numpy as np

PI = math.pi
MU0 = 4.0 * PI * 1.0e-7
QE = 1.602176634e-19
M_AR = 39.948 * 1.6605390666e-27
KB = 1.380649e-23
G0 = 9.80665


@dataclass(frozen=True)
class CopperCoil:
    name: str
    zc: float
    length: float
    r1: float
    r2: float
    turns: int
    i_op: float
    wire_area_mm2: float = 6.0  # 10 AWG / 2x3 mm enameled OFHC copper

    @property
    def ni(self) -> float:
        return self.turns * self.i_op


LAB_COILS: tuple[CopperCoil, ...] = (
    CopperCoil("L1_Helicon", zc=0.095, length=0.110, r1=0.048, r2=0.072, turns=110, i_op=16.0),
    CopperCoil("L2_Choke", zc=0.225, length=0.080, r1=0.045, r2=0.095, turns=325, i_op=80.0),
    CopperCoil("L3_Beach", zc=0.355, length=0.100, r1=0.052, r2=0.088, turns=195, i_op=60.0),
)


@dataclass(frozen=True)
class LabTestbedResult:
    p_rf_nom_kw: float
    f_rf_mhz: float
    b_hel_t: float
    b_choke_t: float
    b_beach_t: float
    mirror_ratio: float
    monotonic_after_choke: bool
    coil_dc_power_kw: float
    water_dt_k: float
    coil_mass_cu_kg: float
    helicon_l_ant_mm: float
    sic_rf_efficiency: float
    mdot_ar_mgs: float
    ar_flow_sccm: float
    thrust_mn: float
    isp_s: float
    eta_thruster_pct: float
    plasma_r_choke_mm: float
    wall_gap_choke_mm: float
    t_tube_max_k: float
    chamber_p_bg_pa: float
    cex_mfp_m: float
    passed: bool


def bz_lab_solenoid(z: np.ndarray | float, coil: CopperCoil) -> np.ndarray:
    """Exact axial Biot-Savart field Bz(z) for a thick rectangular copper solenoid."""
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


def bz_lab_total(z: np.ndarray | float) -> np.ndarray:
    """Sum axial magnetic field from all three benchtop copper coils."""
    z_arr = np.asarray(z, dtype=np.float64)
    total = np.zeros_like(z_arr, dtype=np.float64)
    for c in LAB_COILS:
        total = total + bz_lab_solenoid(z_arr, c)
    return total


def run_lab_3kw_verification(verbose: bool = True) -> LabTestbedResult:
    """Execute complete engineering verification of the 3 kW SOLOMON-T36-LAB testbed."""
    z_grid = np.linspace(0.0, 0.55, 111)
    bz_grid = bz_lab_total(z_grid)

    b_hel = float(bz_lab_total(0.095))
    b_choke = float(bz_lab_total(0.225))
    b_beach = float(bz_lab_total(0.355))
    mirror_ratio = b_choke / b_beach

    after_mask = (z_grid > 0.230) & (z_grid <= 0.55)
    monotonic = bool(np.all(np.diff(bz_grid[after_mask]) <= 1.0e-5))

    # 1. Water-cooled copper coil resistance, power, fill factor, and mass
    rho_cu_330k = 2.0e-8  # OFHC copper at 330 K (57 C)
    p_coils_w = 0.0
    m_coils_kg = 0.0
    fill_ok = True
    for c in LAB_COILS:
        a_wind = c.length * (c.r2 - c.r1)
        # Insulated conductor area (~1.35x bare Cu for enamel + fiberglass + cooling turn)
        fill = (c.turns * c.wire_area_mm2 * 1.0e-6 * 1.35) / a_wind
        if fill > 0.85:
            fill_ok = False
        r_avg = 0.5 * (c.r1 + c.r2)
        l_wire = c.turns * 2.0 * PI * r_avg
        r_ohm = rho_cu_330k * l_wire / (c.wire_area_mm2 * 1.0e-6)
        p_coils_w += (c.i_op**2) * r_ohm
        m_coils_kg += l_wire * (c.wire_area_mm2 * 1.0e-6) * 8960.0

    # Chilled water loop: 6.0 L/min (0.10 kg/s) removes total coil heat
    water_dt_k = p_coils_w / (0.10 * 4184.0)

    # 2. Flux tube clearance in 60 mm ID quartz/AlN tube (R_tube = 30 mm)
    rp_hel = 0.022  # 22 mm plasma radius in Helicon source (8 mm gap to 30 mm tube wall)
    phi_lab = PI * (rp_hel**2) * b_hel
    rp_choke = math.sqrt(phi_lab / (PI * b_choke))
    gap_choke_mm = 30.0 - rp_choke * 1000.0

    # 3. 3.0 kW RF Plasma Source + Open Magnetic Nozzle Performance (Argon)
    # 13.56 MHz ISM band (standard university Helicon band, 650 V / 1200 V SiC/GaN Class-DE RF driver)
    f_rf = 13.56e6
    p_rf = 3000.0
    # Argon propellant flow: 85 sccm = 2.53 mg/s (balances strong thrust vs 4000 L/s university vacuum pump)
    sccm = 85.0
    mdot_ar = sccm * 2.973e-8
    n_dot_ar = mdot_ar / M_AR

    # Ambipolar magnetic-nozzle exhaust energy at 3 kW Helicon (Te = 10.0 eV -> E_exh = 4.2*Te = 42 eV/ion)
    e_exh_ev = 42.0
    ve = math.sqrt(2.0 * e_exh_ev * QE / M_AR)
    isp_s = ve / G0
    thrust_n = mdot_ar * ve
    p_jet = 0.5 * mdot_ar * ve * ve
    eta_thruster = p_jet / p_rf

    # Helicon m=+1 dispersion at f = 13.56 MHz, B_hel, plasma density n_hel (accounting for 4x core peaking)
    cs = math.sqrt(QE * 10.0 / M_AR)
    n_hel = (0.90 * n_dot_ar) / (PI * (rp_hel**2) * cs) * 2.5  # Peak on-axis density in source throat
    k_perp = 3.83 / rp_hel
    rhs_disp = MU0 * QE * n_hel * (2.0 * PI * f_rf) / b_hel
    k_par = math.sqrt((-k_perp**2 + math.sqrt(k_perp**4 + 4.0 * rhs_disp**2)) / 2.0)
    l_ant_mm = (PI / k_par) * 1000.0

    # SiC Class-DE 13.56 MHz RF driver efficiency (650 V / 1200 V SiC MOSFET bridge on 400 V DC)
    eta_sic = 3000.0 / (3000.0 + 165.0)

    # 4. Quartz/AlN discharge tube thermal check (30% of 3 kW = 900 W absorbed over 0.079 m^2 outer area)
    # Forced air / water-cooled sleeve at 310 K (h = 450 W/m^2K water jacket or 180 W/m^2K high-flow air)
    a_tube = 2.0 * PI * 0.030 * 0.42
    q_tube = 900.0 / a_tube  # 11.4 kW/m^2 (very gentle!)
    t_tube_max = 310.0 + q_tube / 250.0 + q_tube * 0.003 / 1.4  # Fused quartz k=1.4 W/mK, 3 mm wall

    # 5. University Vacuum Chamber Pumping Audit
    # Throughput Q [Pa*m^3/s] = sccm * 1.6889e-3
    q_gas_pam3s = sccm * 1.6889e-3  # 0.1436 Pa*m^3/s
    # Standard university electric propulsion vacuum chamber: 4000 L/s (4.0 m^3/s) cryo/turbo pump stack
    s_pump_m3s = 4.0
    p_bg_pa = q_gas_pam3s / s_pump_m3s  # 0.0359 Pa (2.69e-4 Torr)
    n_bg = p_bg_pa / (KB * 300.0)
    sigma_cex = 4.0e-19  # Ar+ on Ar charge-exchange cross-section at 42 eV [m^2]
    cex_mfp_m = 1.0 / (n_bg * sigma_cex)

    passed = (
        fill_ok
        and monotonic
        and (1.8 <= mirror_ratio <= 2.3)
        and (water_dt_k < 20.0)
        and (gap_choke_mm >= 12.0)
        and (90.0 <= l_ant_mm <= 220.0)
        and (thrust_n * 1000.0 >= 30.0)
        and (t_tube_max < 600.0)
        and (p_bg_pa < 0.05)
        and (cex_mfp_m >= 0.25)
    )

    if verbose:
        print("=== v1.0 UNIVERSITY BENCHTOP TESTBED VERIFICATION (SOLOMON-T36-LAB, 3.0 kW) ===")
        print(
            f"Copper Coils (L1-L3, water-cooled): B_hel={b_hel*1e3:.1f} mT | B_choke={b_choke*1e3:.1f} mT | "
            f"B_beach={b_beach*1e3:.1f} mT (Mirror={mirror_ratio:.2f}, Monotonic={monotonic})"
        )
        print(
            f"  DC Power={p_coils_w/1e3:.2f} kW | Cu Mass={m_coils_kg:.1f} kg | "
            f"Chilled Water (6 L/min) dT={water_dt_k:.1f} K"
        )
        print(
            f"RF Helicon (13.56 MHz ISM, SiC Class-DE eta={eta_sic*100:.1f}%): "
            f"P_RF={p_rf/1e3:.1f} kW | L_ant={l_ant_mm:.0f} mm | Choke R_p={rp_choke*1e3:.1f} mm (gap={gap_choke_mm:.1f} mm)"
        )
        print(
            f"Plume & Vacuum Chamber: Ar={sccm:.0f} sccm ({mdot_ar*1e6:.2f} mg/s) -> "
            f"F={thrust_n*1e3:.1f} mN, Isp={isp_s:.0f} s (eta={eta_thruster*100:.1f}%) | "
            f"Tube T_max={t_tube_max:.0f} K"
        )
        print(
            f"  4000 L/s Vacuum Pump: p_bg={p_bg_pa:.4f} Pa ({p_bg_pa/133.322:.2e} Torr) | "
            f"Ar+ CEX mean free path={cex_mfp_m:.2f} m"
        )
        status = "PASSED" if passed else "FAILED"
        print(f">>> SOLOMON-T36-LAB 3 kW TESTBED STATUS: {status} <<<")

    return LabTestbedResult(
        p_rf_nom_kw=p_rf / 1000.0,
        f_rf_mhz=f_rf / 1.0e6,
        b_hel_t=b_hel,
        b_choke_t=b_choke,
        b_beach_t=b_beach,
        mirror_ratio=mirror_ratio,
        monotonic_after_choke=monotonic,
        coil_dc_power_kw=p_coils_w / 1000.0,
        water_dt_k=water_dt_k,
        coil_mass_cu_kg=m_coils_kg,
        helicon_l_ant_mm=l_ant_mm,
        sic_rf_efficiency=eta_sic,
        mdot_ar_mgs=mdot_ar * 1.0e6,
        ar_flow_sccm=sccm,
        thrust_mn=thrust_n * 1000.0,
        isp_s=isp_s,
        eta_thruster_pct=eta_thruster * 100.0,
        plasma_r_choke_mm=rp_choke * 1000.0,
        wall_gap_choke_mm=gap_choke_mm,
        t_tube_max_k=t_tube_max,
        chamber_p_bg_pa=p_bg_pa,
        cex_mfp_m=cex_mfp_m,
        passed=passed,
    )


if __name__ == "__main__":
    res = run_lab_3kw_verification(verbose=True)
    raise SystemExit(0 if res.passed else 1)
