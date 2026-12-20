"""Stage 4: AlN ceramic thermomechanics, 2.5 MPa helium micro-channels, and back-plate cooling."""

import math
from dataclasses import dataclass

from .constants import MU0, PI


@dataclass(frozen=True)
class Stage4Result:
    delta_nak_icrh_mm: float
    delta_nak_hel_mm: float
    dt_aln_peak_k: float
    sigma_th_aln_mpa: float
    sf_aln: float
    t_aln_inner_max_k: float
    v_he_liner_ms: float
    re_he_liner: float
    h_he_liner_wm2k: float
    dp_he_liner_kpa: float
    p_pump_liner_kwe: float
    v_he_ant_ms: float
    h_he_ant_wm2k: float
    t_ant_max_k: float
    p_pump_ant_kwe: float
    p_pump_total_kwe: float
    t_w_backplate_max_k: float
    q_vaporizer_kw: float
    swirl_orifice_d_mm: float
    passed: bool


def run_stage4(verbose: bool = True) -> Stage4Result:
    """Execute Stage 4 verification gate."""
    # 1. NaK-78 RF exclusion proof
    rho_nak = 5.0e-7
    delta_nak_icrh = math.sqrt(rho_nak / (PI * 0.704e6 * MU0))
    delta_nak_hel = math.sqrt(rho_nak / (PI * 2.00e6 * MU0))

    # 2. AlN liner thermomechanics (k = 120 W/mK at 700 K, 5 mm wall)
    k_aln = 120.0
    e_aln = 320.0e9
    alpha_aln = 4.5e-6
    nu_aln = 0.24
    sig_flex = 320.0
    q_peak = 277.0e3
    dt_peak = q_peak * 0.005 / k_aln
    sig_th_peak = (e_aln * alpha_aln * dt_peak) / (2.0 * (1.0 - nu_aln)) / 1.0e6
    sf_aln = sig_flex / sig_th_peak

    # 3. 2.5 MPa helium micro-channels (260 kW design load, 520 K -> 640 K)
    p_he = 2.5e6
    r_he = 2077.0
    t_he_avg = 580.0
    rho_he = p_he / (r_he * t_he_avg)
    cp_he = 5193.0
    mu_he = 3.12e-5
    k_he = 0.245
    pr_he = 0.66
    mdot_he = 260.0e3 / (cp_he * 120.0)

    n_ch = 120
    w_ch = 0.0035
    h_ch = 0.0040
    l_ch = 0.80
    a_ch = w_ch * h_ch
    dh = 2.0 * w_ch * h_ch / (w_ch + h_ch)
    mdot_ch = (mdot_he / 2.0) / n_ch
    v_he = mdot_ch / (rho_he * a_ch)
    re_he = rho_he * v_he * dh / mu_he
    nu_num = 0.023 * (re_he**0.8) * (pr_he**0.4)
    h_conv = nu_num * k_he / dh
    dt_film_peak = q_peak / (h_conv * 1.65)
    t_aln_inner_max = 640.0 + dt_film_peak + dt_peak
    f_darcy = 0.316 * (re_he**-0.25)
    dp_tot = f_darcy * (l_ch / dh) * 0.5 * rho_he * v_he * v_he * 1.8
    p_pump_liner = (mdot_he / rho_he) * dp_tot / 0.72

    # 4. Hollow Cu-Cr-Zr RF antenna cooling (2.5 MPa He branch)
    a_ant_t = PI * (0.011**2)
    v_ant = 0.0375 / (rho_he * a_ant_t)
    re_ant = rho_he * v_ant * 0.022 / mu_he
    h_ant = (0.023 * (re_ant**0.8) * (pr_he**0.4)) * k_he / 0.022
    q_ant = 15000.0 / (PI * 0.022 * 1.2)
    t_ant_max = 527.0 + q_ant / h_ant
    p_pump_ant = (
        (0.15 / rho_he)
        * (0.02 * (1.2 / 0.022) * 0.5 * rho_he * v_ant * v_ant * 2.0)
        / 0.72
    )
    p_pump_tot = p_pump_liner + p_pump_ant

    # 5. Upstream W-25Re back-plate (NaK-78 cooled at 580 K)
    t_w_max = 580.0 + (1.10e6 * 0.004 / 85.0) + (1.10e6 / 35000.0)

    # 6. Liquid argon vaporizer and 8 choked swirl orifices
    q_vap_max = 5.04e-3 * (161.0e3 + 520.0 * 313.0)
    g_star = (
        2.0e5
        * math.sqrt(1.667 / (208.1 * 400.0))
        * ((2.0 / 2.667) ** (2.667 / 1.334))
    )
    d_orif_mm = 2.0 * math.sqrt(((5.04e-3 / g_star) / 0.85 / 8.0) / PI) * 1000.0

    passed = (
        (sf_aln >= 10.0)
        and (t_aln_inner_max < 850.0)
        and (t_ant_max < 700.0)
        and (p_pump_tot < 15000.0)
        and (t_w_max < 1200.0)
    )

    if verbose:
        print("=== STAGE 4 (PYTHON): AlN THERMOMECHANICS & 2.5 MPa He COOLING ===")
        print(f"1. NaK-78 RF exclusion: skin depth = {delta_nak_icrh*1000:.2f} mm @ 0.704 MHz")
        print(
            f"2. AlN Liner (5 mm): dT_peak={dt_peak:.1f}K, sig_th={sig_th_peak:.1f}MPa "
            f"(SF={sf_aln:.1f}x), T_inner_max={t_aln_inner_max:.0f}K"
        )
        print(
            f"3. He 2.5 MPa Liner Channels: v={v_he:.1f}m/s, Re={re_he:.0f}, "
            f"h={h_conv:.0f}W/m2K, dP={dp_tot/1000:.1f}kPa, P_pump={p_pump_liner/1000:.1f}kWe"
        )
        print(
            f"4. Hollow Cu-Cr-Zr RF Antennas: v={v_ant:.1f}m/s, T_Cu_max={t_ant_max:.0f}K, "
            f"Total He pump={p_pump_tot/1000:.1f}kWe"
        )
        print(
            f"5. W-25Re Back-Plate: T_max={t_w_max:.0f}K | "
            f"6. Ar Vaporizer={q_vap_max/1000:.2f}kW, 8x swirl orifices d={d_orif_mm:.2f}mm"
        )
        status = "ALL CHECKS PASSED" if passed else "FAILED"
        print(f"\n>>> STAGE 4 VERIFICATION GATE STATUS: {status} <<<")

    return Stage4Result(
        delta_nak_icrh_mm=delta_nak_icrh * 1000.0,
        delta_nak_hel_mm=delta_nak_hel * 1000.0,
        dt_aln_peak_k=dt_peak,
        sigma_th_aln_mpa=sig_th_peak,
        sf_aln=sf_aln,
        t_aln_inner_max_k=t_aln_inner_max,
        v_he_liner_ms=v_he,
        re_he_liner=re_he,
        h_he_liner_wm2k=h_conv,
        dp_he_liner_kpa=dp_tot / 1000.0,
        p_pump_liner_kwe=p_pump_liner / 1000.0,
        v_he_ant_ms=v_ant,
        h_he_ant_wm2k=h_ant,
        t_ant_max_k=t_ant_max,
        p_pump_ant_kwe=p_pump_ant / 1000.0,
        p_pump_total_kwe=p_pump_tot / 1000.0,
        t_w_backplate_max_k=t_w_max,
        q_vaporizer_kw=q_vap_max / 1000.0,
        swirl_orifice_d_mm=d_orif_mm,
        passed=passed,
    )


if __name__ == "__main__":
    res = run_stage4(verbose=True)
    raise SystemExit(0 if res.passed else 1)
