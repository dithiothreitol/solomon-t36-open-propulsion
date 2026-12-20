"""Stage 3: Helicon and two-phase ICRH RF antennas, Faraday shield, and N+2 SiC MOSFET PPU."""

from dataclasses import dataclass
import math

from .constants import M_AR, MU0, PI, QE


@dataclass(frozen=True)
class Stage3Result:
    f_hel_mhz: float
    f_icrh_mhz: float
    eta_hel: float
    i_hel_max_a: float
    v_hel_peak_kv: float
    p_loss_hel_cruise_kw: float
    eta_icrh: float
    i_icrh_max_a: float
    v_icrh_peak_kv: float
    q_icrh: float
    p_loss_icrh_cruise_kw: float
    eta_dcdc: float
    eta_rf_inv: float
    eta_ppu_tot: float
    p_loss_ppu_kw: float
    sic_p_dev_w: float
    sic_tj_c: float
    passed: bool


def run_stage3(verbose: bool = True) -> Stage3Result:
    """Execute Stage 3 verification gate."""
    b_icrh = 1.831
    f_icrh = QE * b_icrh / (2.0 * PI * M_AR)
    w_icrh = 2.0 * PI * f_icrh
    f_hel = 2.00e6
    w_hel = 2.0 * PI * f_hel
    rho_ag = 2.9e-8

    # 1. Helicon antenna
    delta_hel = math.sqrt(rho_ag / (PI * f_hel * MU0))
    rs_hel = rho_ag / delta_hel
    w_eff_hel = PI * 0.024 * 0.65
    r_ohm_hel = rs_hel * (1.45 / w_eff_hel)
    rp_hel = 2.20
    r_shield_hel = 0.12
    r_tot_hel = rp_hel + r_ohm_hel + r_shield_hel
    eta_hel_calc = rp_hel / r_tot_hel
    l_hel = 0.38e-6
    x_hel = w_hel * l_hel
    i_hel_max = math.sqrt(0.89e6 / r_tot_hel)
    v_hel_rms = i_hel_max * math.sqrt(r_tot_hel**2 + x_hel**2)
    v_hel_peak = v_hel_rms * 1.414
    p_loss_hel_cruise = (0.44e6 / r_tot_hel) * (r_ohm_hel + r_shield_hel)

    # 2. Rotating-field 2-phase ICRH antenna
    delta_icrh = math.sqrt(rho_ag / (PI * f_icrh * MU0))
    rs_icrh = rho_ag / delta_icrh
    w_eff_icrh = PI * 0.028 * 0.65
    r_ohm_icrh = rs_icrh * (2.40 / w_eff_icrh)
    rp_icrh = 2.40
    r_far_icrh = 0.14
    r_cap_esr = 0.03
    r_tot_icrh = rp_icrh + r_ohm_icrh + r_far_icrh + r_cap_esr
    eta_icrh_calc = rp_icrh / r_tot_icrh

    l_icrh = 0.85e-6
    x_icrh = w_icrh * l_icrh
    p_ph_max = 1.485e6
    p_ph_cruise = 1.445e6
    i_icrh_max = math.sqrt(p_ph_max / r_tot_icrh)
    v_icrh_rms = i_icrh_max * math.sqrt(r_tot_icrh**2 + x_icrh**2)
    v_icrh_peak = v_icrh_rms * math.sqrt(2.0)
    p_loss_icrh_cruise = (
        2.0 * (p_ph_cruise / r_tot_icrh) * (r_ohm_icrh + r_far_icrh + r_cap_esr)
    )

    # 3. Modular N+2 SiC MOSFET PPU (10 kV DC -> 800 V DC -> 0.704 MHz ZVS)
    eta_dcdc = 0.972
    p_dc_mod = 3.625e6 * eta_dcdc / 10.0
    i_leg = (p_dc_mod / (800.0 * 0.9)) / 4.0
    p_cond_mod = 4 * 2 * (i_leg**2 * 0.012)
    p_sw_mod = 16 * 0.30e-3 * f_icrh
    p_mag_drv = 5500.0
    p_loss_rf_mod = p_cond_mod + p_sw_mod + p_mag_drv
    eta_rf_inv = 1.0 - (p_loss_rf_mod / p_dc_mod)
    eta_ppu_tot = eta_dcdc * eta_rf_inv
    p_loss_ppu_tot = 3.625e6 * (1.0 - eta_ppu_tot)

    p_dev = (p_cond_mod + p_sw_mod) / 16.0
    dt_j = p_dev * 0.12
    t_cp_c = 85.0
    tj_c = t_cp_c + dt_j

    passed = (
        (eta_hel_calc >= 0.85)
        and (eta_icrh_calc >= 0.88)
        and (v_icrh_peak < 15000.0)
        and (eta_ppu_tot >= 0.915)
        and (tj_c <= 150.0)
    )

    if verbose:
        print("=== STAGE 3 (PYTHON): RF ANTENNAS, FARADAY SHIELD & SiC PPU ===")
        print(
            f"Helicon (2.00 MHz): eta={eta_hel_calc*100:.1f}% | I_rms={i_hel_max:.0f}A "
            f"V_peak={v_hel_peak/1000:.1f}kV | Cruise loss={p_loss_hel_cruise/1000:.1f}kW"
        )
        print(
            f"ICRH ({f_icrh/1e6:.3f} MHz, 2-phase): eta={eta_icrh_calc*100:.1f}% | "
            f"I_rms={i_icrh_max:.0f}A V_peak={v_icrh_peak/1000:.2f}kV (Q={x_icrh/r_tot_icrh:.2f}) | "
            f"Cruise loss={p_loss_icrh_cruise/1000:.1f}kW"
        )
        print(
            f"SiC PPU: eta_tot={eta_ppu_tot*100:.2f}% | Waste heat={p_loss_ppu_tot/1000:.0f}kW | "
            f"P_dev={p_dev:.0f}W -> Tj={tj_c:.1f}C (limit 150C)"
        )
        status = "ALL CHECKS PASSED" if passed else "FAILED"
        print(f"\n>>> STAGE 3 VERIFICATION GATE STATUS: {status} <<<")

    return Stage3Result(
        f_hel_mhz=f_hel / 1.0e6,
        f_icrh_mhz=f_icrh / 1.0e6,
        eta_hel=eta_hel_calc,
        i_hel_max_a=i_hel_max,
        v_hel_peak_kv=v_hel_peak / 1000.0,
        p_loss_hel_cruise_kw=p_loss_hel_cruise / 1000.0,
        eta_icrh=eta_icrh_calc,
        i_icrh_max_a=i_icrh_max,
        v_icrh_peak_kv=v_icrh_peak / 1000.0,
        q_icrh=x_icrh / r_tot_icrh,
        p_loss_icrh_cruise_kw=p_loss_icrh_cruise / 1000.0,
        eta_dcdc=eta_dcdc,
        eta_rf_inv=eta_rf_inv,
        eta_ppu_tot=eta_ppu_tot,
        p_loss_ppu_kw=p_loss_ppu_tot / 1000.0,
        sic_p_dev_w=p_dev,
        sic_tj_c=tj_c,
        passed=passed,
    )


if __name__ == "__main__":
    res = run_stage3(verbose=True)
    raise SystemExit(0 if res.passed else 1)
