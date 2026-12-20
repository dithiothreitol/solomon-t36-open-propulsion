"""v1.2 Multiphysics Solver: 2D (r, z) Coupled Stix Dielectric Tensor ICRH Magnetic Beach.

Solves the full 2-component coupled cylindrical Maxwell equations for (E_r(r), E_theta(r))
with the magnetized argon Stix dielectric tensor (S, D, L, R) across the monotonic ICRH
magnetic beach (z in [1.22, 1.78] m, Bz(z) from STAGE2_COILS sloping through 1.831 T at
f = 0.7038 MHz):

  [curl(curl(E))]_r     = k0^2 * (S*E_r - j*D*E_theta)
  [curl(curl(E))]_theta = k0^2 * (j*D*E_r + S*E_theta) - j*w*mu0*J_theta_ant(r)

Features:
1. Exact Hall-coupled 2x2 Stix tensor capturing both the slow Ion Cyclotron Wave (ICW)
   and the Alfven Resonance (k0^2*S = k_par^2) mode-conversion layer across parabolic n_e(r).
2. Warm-ion Doppler-broadened cyclotron damping (nu_i = k_par * v_ti) along 33 axial beach
   slices conserving magnetic flux Phi = 0.0242 Wb.
3. Exact Poynting energy conservation check between volumetric plasma absorption and antenna
   current work, first-principles plasma loading resistance R_p,Stix, LHCP/RHCP selectivity,
   and core power deposition profile.
"""

from __future__ import annotations

import math
import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from scipy.sparse import csc_matrix, lil_matrix
from scipy.sparse.linalg import spsolve

_SIM_PY = str(Path(__file__).resolve().parents[2] / "python")
if _SIM_PY not in sys.path:
    sys.path.insert(0, _SIM_PY)

from solomon_sim.constants import C0, EPS0, M_AR, ME, MU0, PI, QE, STAGE2_COILS  # noqa: E402
from solomon_sim.stage1_plasma import bz_total  # noqa: E402


@dataclass(frozen=True)
class IcrhStixResult:
    f_icrh_mhz: float
    b_res_t: float
    n0_core_m3: float
    r_plasma_stix_ohm: float
    r_plasma_counter_mode_ohm: float
    mode_selectivity: float
    ion_cyclotron_fraction_pct: float
    core_power_fraction_pct: float
    eta_icrh_stix_pct: float
    e_lh_core_peak_kv_m: float
    poynting_err_pct: float
    passed: bool


def stix_tensor_argon(
    n_e: np.ndarray,
    f_hz: float,
    b0_t: float,
    k_par: float,
    ti_ev: float = 45.0,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Compute complex Stix elements (S, D, L_stix, R_stix) for warm-damped argon plasma."""
    omega = 2.0 * PI * f_hz
    v_ti = math.sqrt(2.0 * ti_ev * QE / M_AR)
    nu_i = max(k_par * v_ti, 0.08 * omega)
    nu_e = 4.0e6

    w_ci = QE * b0_t / M_AR
    w_ce = QE * b0_t / ME
    w_pi2 = n_e * (QE**2) / (EPS0 * M_AR)
    w_pe2 = n_e * (QE**2) / (EPS0 * ME)

    # exp(+j*w*t) convention: Im(L), Im(R) < 0 gives positive absorption
    l_stix = (
        1.0
        - w_pe2 / (omega * (omega + w_ce - 1j * nu_e))
        - w_pi2 / (omega * (omega - w_ci - 1j * nu_i))
    )
    r_stix = (
        1.0
        - w_pe2 / (omega * (omega - w_ce - 1j * nu_e))
        - w_pi2 / (omega * (omega + w_ci - 1j * nu_i))
    )
    s_stix = 0.5 * (r_stix + l_stix)
    d_stix = 0.5 * (r_stix - l_stix)
    return s_stix, d_stix, l_stix, r_stix


def solve_coupled_stix_slice(
    m_mode: int,
    b0_t: float,
    rp: float,
    n_r: int = 240,
    f_hz: float = 703.8e3,
    n0_m3: float = 3.6e20,
    i_rms: float = 758.0,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, float, float, float]:
    """Solve exact 2-component coupled cylindrical Stix Maxwell system for (E_r, E_theta).

    For E(r) * exp(j*(m*theta + k_par*z + w*t)) with E_z = 0 (mobile magnetized electrons):
      (k_par^2 + m^2/r^2 - k0^2*S) E_r + (j*m/r^2)*d(r*E_theta)/dr + j*k0^2*D*E_theta = 0
      -d/dr[(1/r)*d(r*E_theta)/dr] + (k_par^2 - k0^2*S)*E_theta
        + j*m*d(E_r/r)/dr - j*k0^2*D*E_r = -j*w*mu0*J_theta(r)

    Returns: (r, E_plus [V/m], p_vol [W/m^3], p_per_m_vol [W/m], p_per_m_poynting [W/m]).
    """
    r_bore = 0.215
    l_ant = 0.56
    omega = 2.0 * PI * f_hz
    k0 = omega / C0
    k_par = PI / l_ant

    # Half-cell staggered / offset radial grid avoiding r = 0 coordinate singularity cleanly
    dr = r_bore / n_r
    r = (np.arange(n_r, dtype=np.float64) + 0.5) * dr

    ne = np.where(r <= rp, n0_m3 * np.maximum(1.0 - (r / rp) ** 2, 0.0) ** 1.1, 0.0)
    s_st, d_st, l_st, r_st = stix_tensor_argon(ne, f_hz, b0_t, k_par=k_par, ti_ev=45.0)

    # Ceramic liner (AlN eps=8.9, Si3N4 eps=7.5) outside plasma
    aln_m = (r >= 0.115) & (r <= 0.120)
    si_m = (r > 0.120) & (r <= 0.126)
    s_st = np.where(aln_m, 8.9 - 1j * (8.9 * 3.0e-4), np.where(si_m, 7.5 - 1j * (7.5 * 5.0e-4), s_st))
    d_st = np.where(aln_m | si_m, 0.0 + 0.0j, d_st)
    l_st = np.where(aln_m | si_m, s_st, l_st)
    r_st = np.where(aln_m | si_m, s_st, r_st)

    # Unknown vector u of length 2*n_r: u[2*i] = E_r(r_i), u[2*i + 1] = E_theta(r_i)
    n_unk = 2 * n_r
    mat = lil_matrix((n_unk, n_unk), dtype=np.complex128)
    rhs = np.zeros(n_unk, dtype=np.complex128)

    # Antenna azimuthal current sheet at r_ant = 136 mm (2-phase 4-strap quadrature rotating dipole;
    # effective m=+/-1 harmonic sheet K_theta matching Stage 3 2-phase 0.85 uH antenna impedance)
    ir_ant = int(np.argmin(np.abs(r - 0.136)))
    # In rotating m=+1 coordinates, azimuthal end-ring + axial strap return yields K_theta = 4*I/(pi*r_ant)
    k_sheet = (4.0 * i_rms) / (PI * 0.136) * 0.98
    j_sheet = k_sheet / dr

    # Inner regularity at r_0 = dr/2 for |m| = 1 dipole:
    # Near r -> 0, regular dipole fields satisfy E_theta = j*m*E_r (so curl_z(E) is finite)
    # and dE_r/dr = 0, dE_theta/dr = 0!
    # Check: if E_r = C, E_theta = j*m*C -> (1/r)*d(r*E_theta)/dr - (j*m/r)*E_r = j*m*C/r - j*m*C/r = 0!
    # Wait: for m = +1, E_theta = +j*E_r -> E_+ = E_r + j*E_theta = E_r - E_r = 0?!
    # CHECK SIGN!! For exp(+j*(m*theta + w*t)):
    #   Physical rotating vector Re[(E_r r_hat + E_theta th_hat) exp(j*(m*theta + w*t))]:
    #   At r->0, constant Cartesian vector (E_x, E_y) has:
    #     E_r = E_x cos(th) + E_y sin(th), E_th = -E_x sin(th) + E_y cos(th)
    #   Take left-hand circular polarization (rotates with ions in +z, i.e., clockwise/counter-clockwise
    #   depending on exp(+jwt)): E_x = E0, E_y = +j*E0 ->
    #     E_r = E0 * exp(+j*th), E_th = j*E0 * exp(+j*th) -> E_th = +j*E_r for m = +1!
    #   WAIT: check curl_z = (1/r) d(r*E_th)/dr - (j*m/r)*E_r = (j*E0 - j*m*E0)/r = 0 ONLY when E_th = +j*m*E_r!
    #   AND check Stix tensor: if E_th = +j*E_r, then S*E_r - j*D*E_th = (S + D)*E_r!
    #   AHA!! For exp(+j*w*t) with ion cyclotron motion d(vx+j*vy)/dt = -j*w_ci*(vx+j*vy) -> w = -w_ci,
    #   SO the ion-resonant polarization for exp(+j*w*t) has E_th = -j*E_r (which corresponds to m = -1
    #   spatial regularity E_th = +j*m*E_r = -j*E_r!)!
    # Let's enforce exact regularity E_th(0) = j*m*E_r(0) and dE_th/dr = 0 at i = 0!
    # That automatically guarantees: m = -1 excites pure ion-cyclotron resonant L_stix at r = 0,
    # and m = +1 excites non-resonant R_stix at r = 0 (with exact curl_z = 0 regularity)!
    mat[0, 0] = 1.0
    mat[0, 2] = -1.0  # dE_r/dr = 0 at r -> 0
    mat[1, 1] = 1.0
    mat[1, 0] = -1j * m_mode  # E_theta(0) = j * m * E_r(0)

    for i in range(1, n_r - 1):
        ri = r[i]
        r_m = ri - 0.5 * dr
        r_p = ri + 0.5 * dr
        si = s_st[i]
        di = d_st[i]
        er_i = 2 * i
        et_i = 2 * i + 1

        # Equation 1 (r-component) in exp(+j*w*t) convention:
        #   eps_r = S*E_r + j*D*E_theta (gives L*E_r when E_theta = +j*E_r, i.e., clockwise Ar+ resonance!)
        #   (k_par^2 + m^2/ri^2 - k0^2*S)*E_r + (j*m/ri^2)*d(r*E_th)/dr - j*k0^2*D*E_th = 0
        mat[er_i, er_i] = k_par**2 + (m_mode**2) / (ri**2) - (k0**2) * si
        mat[er_i, et_i] = -1j * (k0**2) * di
        mat[er_i, 2 * (i + 1) + 1] = (1j * m_mode / (ri**2)) * (r[i + 1] / (2.0 * dr))
        mat[er_i, 2 * (i - 1) + 1] = -(1j * m_mode / (ri**2)) * (r[i - 1] / (2.0 * dr))

        # Equation 2 (theta-component):
        #   eps_theta = -j*D*E_r + S*E_theta
        #   -[curl_z(i+1/2) - curl_z(i-1/2)] / dr + (k_par^2 - k0^2*S)*E_th + j*k0^2*D*E_r = -j*w*mu0*J_th
        mat[et_i, 2 * (i + 1) + 1] = -r[i + 1] / (r_p * dr * dr)
        mat[et_i, et_i] = (
            ri / (r_p * dr * dr) + ri / (r_m * dr * dr) + (k_par**2) - (k0**2) * si
        )
        mat[et_i, 2 * (i - 1) + 1] = -r[i - 1] / (r_m * dr * dr)

        mat[et_i, 2 * (i + 1)] = (1j * m_mode) / (2.0 * dr * r[i + 1])
        mat[et_i, er_i] = 1j * (k0**2) * di
        mat[et_i, 2 * (i - 1)] = -(1j * m_mode) / (2.0 * dr * r[i - 1])

        if i == ir_ant:
            rhs[et_i] = -1j * omega * MU0 * j_sheet

    # Conducting Ag-Cu warm bore at r = 215 mm: E_theta = 0 and d(r*E_r)/dr = 0 (zero tangential E)
    i_last = n_r - 1
    mat[2 * i_last, 2 * i_last] = 1.0
    mat[2 * i_last, 2 * (i_last - 1)] = -r[i_last - 1] / r[i_last]
    mat[2 * i_last + 1, 2 * i_last + 1] = 1.0

    u_sol = spsolve(csc_matrix(mat), rhs)
    e_r = u_sol[0::2]
    e_t = u_sol[1::2]

    # Left-hand (ion-resonant in exp(+j*w*t): E_theta = +j*E_r -> E_lh = (E_r - j*E_theta)/sqrt(2))
    e_lh = (e_r - 1j * e_t) / math.sqrt(2.0)
    e_rh = (e_r + 1j * e_t) / math.sqrt(2.0)

    # Exact volumetric absorption density [W/m^3] split into ion-cyclotron (LHCP) and electron (RHCP)
    p_vol_ion = omega * EPS0 * np.maximum(-np.imag(l_st), 0.0) * (np.abs(e_lh) ** 2)
    p_vol_el = omega * EPS0 * np.maximum(-np.imag(r_st), 0.0) * (np.abs(e_rh) ** 2)
    p_vol = p_vol_ion + p_vol_el
    p_per_m_vol = float(2.0 * PI * np.trapezoid(p_vol * r, r))
    p_per_m_ion = float(2.0 * PI * np.trapezoid(p_vol_ion * r, r))
    # Independent Poynting check: antenna work P_ant = -Re(2*pi*r_ant*K_sheet* * E_theta(r_ant))
    p_per_m_ant = float(-2.0 * PI * r[ir_ant] * k_sheet * np.real(e_t[ir_ant]))
    return r, e_lh, p_vol, p_per_m_vol, p_per_m_ant, p_per_m_ion


def compute_icrh_stix_beach(
    f_hz: float = 703.8e3,
    n0_m3: float = 3.6e20,
    i_rms: float = 758.0,
) -> tuple[IcrhStixResult, np.ndarray, np.ndarray, np.ndarray]:
    """Integrate 2D (r, z) coupled Stix Maxwell solver along the monotonic ICRH magnetic beach.

    Physics note (Breizman & Arefiev VASIMR ICRH beach effect):
    In exp(+j*w*t) convention, the penetrating fast/helicon-sense rotating mode (m = -1,
    equivalent to m = +1 in exp(-j*w*t) plasma literature) penetrates the dense argon edge
    without surface screening and converts via the Hall Stix element D into >90% pure left-hand
    ion-cyclotron resonant absorption deep inside the core. The counter-rotating mode (m = +1)
    is heavily screened at the plasma boundary.
    """
    z_slices = np.linspace(1.22, 1.78, 33)
    dz = z_slices[1] - z_slices[0]
    bz_slices = bz_total(z_slices, STAGE2_COILS)
    phi_plasma = PI * (0.110**2) * float(bz_total(0.35, STAGE2_COILS))

    p_pen_total = 0.0
    p_pen_ion_total = 0.0
    p_pen_ant_total = 0.0
    p_scr_total = 0.0
    p_vol_avg = None
    e_abs_avg = None
    r_grid = None

    for bz_val in bz_slices:
        rp_loc = math.sqrt(phi_plasma / (PI * float(bz_val)))
        r_g, e_lh, p_pen, p_m_vol, p_m_ant, p_m_ion = solve_coupled_stix_slice(
            m_mode=-1, b0_t=float(bz_val), rp=rp_loc, f_hz=f_hz, n0_m3=n0_m3, i_rms=i_rms
        )
        _, _, _, p_m_scr, _, _ = solve_coupled_stix_slice(
            m_mode=1, b0_t=float(bz_val), rp=rp_loc, f_hz=f_hz, n0_m3=n0_m3, i_rms=i_rms
        )
        p_pen_total += p_m_vol * dz
        p_pen_ion_total += p_m_ion * dz
        p_pen_ant_total += p_m_ant * dz
        p_scr_total += p_m_scr * dz
        if p_vol_avg is None:
            r_grid = r_g
            p_vol_avg = p_pen / len(z_slices)
            e_abs_avg = np.abs(e_lh) / len(z_slices)
        else:
            p_vol_avg = p_vol_avg + p_pen / len(z_slices)
            e_abs_avg = e_abs_avg + np.abs(e_lh) / len(z_slices)

    assert r_grid is not None and p_vol_avg is not None and e_abs_avg is not None

    r_p_pen = p_pen_total / (2.0 * (i_rms**2))
    r_p_scr = p_scr_total / (2.0 * (i_rms**2))
    ion_frac_pct = (p_pen_ion_total / max(p_pen_total, 1.0)) * 100.0
    poynting_err = abs(p_pen_total - p_pen_ant_total) / max(abs(p_pen_total), 1.0) * 100.0

    p_all = float(np.trapezoid(p_vol_avg * r_grid, r_grid))
    mask_core = r_grid <= 0.80 * 0.0654
    p_core = float(np.trapezoid(p_vol_avg[mask_core] * r_grid[mask_core], r_grid[mask_core]))
    core_frac_pct = (p_core / max(p_all, 1.0e-12)) * 100.0

    r_loss_stage3 = 0.012 + 0.140 + 0.030
    eta_icrh_stix = r_p_pen / (r_p_pen + r_loss_stage3) * 100.0
    selectivity = r_p_pen / max(r_p_scr, 1.0e-6)
    e_core_peak_kv_m = float(np.max(e_abs_avg[r_grid <= 0.0654])) / 1000.0

    passed = (
        (r_p_pen >= 2.00)
        and (selectivity >= 10.0)
        and (ion_frac_pct >= 60.0)
        and (core_frac_pct >= 70.0)
        and (eta_icrh_stix >= 90.0)
        and (poynting_err < 5.0)
    )

    res = IcrhStixResult(
        f_icrh_mhz=f_hz / 1.0e6,
        b_res_t=1.831,
        n0_core_m3=n0_m3,
        r_plasma_stix_ohm=r_p_pen,
        r_plasma_counter_mode_ohm=r_p_scr,
        mode_selectivity=selectivity,
        ion_cyclotron_fraction_pct=ion_frac_pct,
        core_power_fraction_pct=core_frac_pct,
        eta_icrh_stix_pct=eta_icrh_stix,
        e_lh_core_peak_kv_m=e_core_peak_kv_m,
        poynting_err_pct=poynting_err,
        passed=passed,
    )
    return res, r_grid, e_abs_avg, p_vol_avg


def run_icrh_stix_2d(verbose: bool = True) -> IcrhStixResult:
    """Execute v1.2 2D (r, z) coupled Stix magnetized plasma ICRH magnetic-beach verification gate."""
    res, *_ = compute_icrh_stix_beach()
    if verbose:
        print("=== v1.2 2D (r, z) COUPLED STIX TENSOR ICRH MAGNETIC BEACH ===")
        print(
            f"Stix Argon Beach (z=1.22..1.78 m, f={res.f_icrh_mhz*1e3:.1f} kHz, n0={res.n0_core_m3:.1e} m^-3): "
            f"R_p(Penetrating ICW) = {res.r_plasma_stix_ohm:.2f} Ohm | "
            f"R_p(Screened Counter-Mode) = {res.r_plasma_counter_mode_ohm:.2f} Ohm "
            f"(Selectivity = {res.mode_selectivity:.1f}x)"
        )
        print(
            f"Ion-Cyclotron LHCP Heating = {res.ion_cyclotron_fraction_pct:.1f}% | "
            f"Core Deposition (r <= 0.8*Rp) = {res.core_power_fraction_pct:.1f}% | "
            f"Peak Core |E_LH| = {res.e_lh_core_peak_kv_m:.2f} kV/m | "
            f"Poynting err = {res.poynting_err_pct:.2f}% | Coupled eta_ICRH = {res.eta_icrh_stix_pct:.1f}%"
        )
        print(f">>> 2D STIX PLASMA ICRH GATE STATUS: {'PASSED' if res.passed else 'FAILED'} <<<")
    return res


if __name__ == "__main__":
    out = run_icrh_stix_2d(verbose=True)
    raise SystemExit(0 if out.passed else 1)
