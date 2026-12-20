"""Stage 6: Independent Red-Team audit (coupled inductance, eddy losses, ICRH skin depth, HEMO)."""

import math
from dataclasses import dataclass

import numpy as np

from .constants import C0, EPS0, G0, M_AR, MU0, MU_MARS, PI, QE, R_MARS, SIGMA_SB


@dataclass(frozen=True)
class Stage6Result:
    inductance_matrix_h: np.ndarray
    l_series_total_h: float
    e_mag_exact_mj: float
    m23_h: float
    bore_eddy_ti_kw: float
    bore_eddy_ag_cu_kw: float
    ion_skin_depth_mm: float
    di_over_rp: float
    alfven_speed_kms: float
    icw_wavelength_m: float
    t_rad_pbn_inner_k: float
    t_rad_aln_inner_k: float
    t_aln_2p5mpa_he_k: float
    hemo_argon_t: float
    lmo_argon_t: float
    passed: bool


def _mutual_inductance_loops(r1: float, z1: float, r2: float, z2: float, n_phi: int = 32) -> float:
    """Numerical Neumann integral for mutual inductance between two coaxial loops."""
    dphi = PI / n_phi
    cos_p = np.cos((np.arange(n_phi, dtype=np.float64) + 0.5) * dphi)
    dz = z1 - z2
    d2 = r1 * r1 + r2 * r2 - 2.0 * r1 * r2 * cos_p + dz * dz
    valid = d2 >= 1.0e-8
    s = float(np.sum(np.where(valid, cos_p / np.sqrt(np.where(valid, d2, 1.0)), 0.0)))
    return MU0 * r1 * r2 * s * dphi


def run_stage6(verbose: bool = True) -> Stage6Result:
    """Execute Stage 6 independent Red-Team audit gate."""
    coils = (
        ("C1", 0.35, 0.56, 0.2300, 425),
        ("C2", 0.95, 0.32, 0.2075, 2333),
        ("C3", 1.52, 0.56, 0.2450, 1533),
        ("C4", 2.12, 0.24, 0.3525, 433),
    )

    l_mat = np.zeros((4, 4), dtype=np.float64)
    ns = 4
    for i in range(4):
        _, zci, li, ri, ni = coils[i]
        for j in range(4):
            if i == j:
                l_mat[i, j] = (MU0 * ni * ni * PI * ri * ri) / (li + 0.9 * ri)
            else:
                _, zcj, lj, rj, nj = coils[j]
                m_sum = 0.0
                for a in range(ns):
                    za = (zci - 0.5 * li) + (a + 0.5) * (li / ns)
                    for b in range(ns):
                        zb = (zcj - 0.5 * lj) + (b + 0.5) * (lj / ns)
                        m_sum += _mutual_inductance_loops(ri, za, rj, zb, n_phi=32)
                l_mat[i, j] = (ni / ns) * (nj / ns) * m_sum

    l_series_tot = float(np.sum(l_mat))
    e_exact_mj = 0.5 * l_series_tot * 600.0 * 600.0 / 1.0e6

    # Audit 2: RF eddy currents in 380 K cryostat inner warm bore
    k_rms = (758.0 / (PI * 0.136)) * ((0.136 / 0.215) ** 2) * 1.2
    a_bore = 2.0 * PI * 0.215 * 0.65

    def _bore_loss_kw(rho: float) -> float:
        delta = math.sqrt(rho / (PI * 0.704e6 * MU0))
        rs = rho / delta
        return (2.0 * rs * k_rms * k_rms * a_bore) / 1000.0

    p_eddy_ti = _bore_loss_kw(1.7e-6)
    p_eddy_ag_cu = _bore_loss_kw(2.0e-8)

    # Audit 3: ICRH ion skin depth and Alfven wavelength
    n_icrh = 3.6e20
    w_pi = math.sqrt(n_icrh * QE * QE / (EPS0 * M_AR))
    d_i = C0 / w_pi
    v_a = 1.831 / math.sqrt(MU0 * n_icrh * M_AR)
    w_ci = QE * 1.831 / M_AR
    lam_a = 2.0 * PI * v_a / w_ci

    # Audit 4: Radiation-cooled pBN/AlN failure vs active He liner cooling
    a_liner = 2.0 * PI * (0.15 * 0.55 + 0.08 * 0.35 + 0.115 * 0.65)
    q_rad_avg = 215.0e3 / a_liner
    q_rad_peak = q_rad_avg * 1.5
    eps_eff = 0.74
    t_rad_peak = ((q_rad_peak / (eps_eff * SIGMA_SB)) + (580.0**4)) ** 0.25
    t_rad_pbn_in = t_rad_peak + q_rad_peak * 0.003 / 2.5
    t_rad_aln_in = t_rad_peak + q_rad_peak * 0.005 / 65.0

    p_he25 = 2.5e6
    rho25 = p_he25 / (2077.0 * 580.0)
    mdot25 = 260.0e3 / (5193.0 * 120.0)
    v25 = (mdot25 / 2.0 / 120.0) / (rho25 * 0.0035 * 0.0040)
    dh = 2.0 * 0.0035 * 0.0040 / (0.0035 + 0.0040)
    re25 = rho25 * v25 * dh / 3.12e-5
    h25 = (0.023 * (re25**0.8) * (0.66**0.4)) * 0.245 / dh
    t_aln_2p5mpa = 640.0 + (q_rad_peak / (h25 * 1.65)) + (q_rad_peak * 0.005 / 120.0)

    # Audit 5: Mars parking orbit delta-v (1-Sol HEMO vs 400 km circular LMO)
    rp = R_MARS + 500.0e3
    ra = R_MARS + 33800.0e3
    a_hemo = 0.5 * (rp + ra)
    v_esc_rp = math.sqrt(2.0 * MU_MARS / rp)
    v_hemo_rp = math.sqrt(MU_MARS * (2.0 / rp - 1.0 / a_hemo))
    dv_imp_1way = v_esc_rp - v_hemo_rp
    dv_lt_rt_hemo = 2.0 * dv_imp_1way * 1.35

    v_lmo = math.sqrt(MU_MARS / (R_MARS + 400.0e3))
    dv_lt_rt_lmo = 2.0 * v_lmo

    m_arr = 287.8
    prop_hemo = m_arr * (1.0 - math.exp(-dv_lt_rt_hemo / (4500.0 * G0)))
    prop_lmo = m_arr * (1.0 - math.exp(-dv_lt_rt_lmo / (4500.0 * G0)))

    passed = (l_series_tot < 3.5) and ((d_i / 0.0654) > 1.0) and (prop_hemo <= 8.0)

    if verbose:
        print("=== STAGE 6 (PYTHON): INDEPENDENT RED-TEAM AUDIT ===")
        print(
            f"Audit 1 (4x4 Coupled L): L_tot={l_series_tot:.2f}H, M23={l_mat[1,2]:.2f}H, "
            f"E_mag={e_exact_mj:.2f}MJ"
        )
        print(
            f"Audit 2 (Warm Bore Eddy): Bare Ti-6Al-4V={p_eddy_ti:.2f}kW vs "
            f"Silver-plated Cu={p_eddy_ag_cu:.2f}kW"
        )
        print(
            f"Audit 3 (ICRH Skin Depth): d_i={d_i*1000:.1f}mm (d_i/R_p={d_i/0.0654:.2f}), "
            f"v_A={v_a/1000:.0f}km/s, lam_A={lam_a:.2f}m"
        )
        print(
            f"Audit 4 (Liner Trade): Rad pBN={t_rad_pbn_in:.0f}K, Rad AlN={t_rad_aln_in:.0f}K "
            f"vs Active 2.5 MPa He={t_aln_2p5mpa:.0f}K"
        )
        print(
            f"Audit 5 (Mars Orbit): 1-Sol HEMO={prop_hemo:.1f}t argon vs "
            f"400km LMO={prop_lmo:.1f}t argon"
        )
        status = "ALL RED-TEAM AUDITS PASSED" if passed else "FAILED"
        print(f"\n>>> RED-TEAM AUDIT GATE STATUS: {status} <<<")

    return Stage6Result(
        inductance_matrix_h=l_mat,
        l_series_total_h=l_series_tot,
        e_mag_exact_mj=e_exact_mj,
        m23_h=float(l_mat[1, 2]),
        bore_eddy_ti_kw=p_eddy_ti,
        bore_eddy_ag_cu_kw=p_eddy_ag_cu,
        ion_skin_depth_mm=d_i * 1000.0,
        di_over_rp=d_i / 0.0654,
        alfven_speed_kms=v_a / 1000.0,
        icw_wavelength_m=lam_a,
        t_rad_pbn_inner_k=t_rad_pbn_in,
        t_rad_aln_inner_k=t_rad_aln_in,
        t_aln_2p5mpa_he_k=t_aln_2p5mpa,
        hemo_argon_t=prop_hemo,
        lmo_argon_t=prop_lmo,
        passed=passed,
    )


if __name__ == "__main__":
    res = run_stage6(verbose=True)
    raise SystemExit(0 if res.passed else 1)
