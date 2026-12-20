"""v1.2 Multiphysics Solver: 2D Axisymmetric Two-Fluid Magnetic Nozzle Detachment Model.

Computes exact 2D axisymmetric magnetic field (Br, Bz) and magnetic flux function psi(r, z)
from the locked 600 A STAGE2_COILS (C1 to C4), then integrates a bundle of Ar+ ion streamlines
from the ICRH resonance zone (z = 1.50 m) through the open magnetic nozzle (z = 4.50 m).

Physics included:
1. Exact Biot-Savart 2D (Br, Bz) and flux surfaces psi(r, z) = 2*pi * integral_0^r Bz r' dr'
2. Self-consistent adiabatic mirror acceleration (-mu * grad_par(B)) plus polytropic electron
   ambipolar acceleration (Te0 = 6.0 eV -> ~18 eV boost matching Stage 1)
3. Two-fluid Alfven-Mach ion demagnetization: while M_A << 1, ions follow the expanding magnetic
   flux surfaces via frozen-in electron ambipolar electric fields (E_perp + v_e x B = 0); as the
   local Alfven Mach number M_A = v / v_A crosses unity (B ~ B_det), radial magnetic guiding
   scales down as 1 / (1 + M_A^2), allowing heavy Ar+ ions to detach cleanly INWARD relative to
   the flaring vacuum magnetic field lines.
4. Direct extraction of 2D detachment plane (z_det, R_det), plume half-angle, geometric nozzle
   efficiency eta_div = <cos(theta)>^2 vs Stage 1 baseline (92%), and zero ion turn-back.
"""

from __future__ import annotations

import math
import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp

_SIM_PY = str(Path(__file__).resolve().parents[2] / "python")
if _SIM_PY not in sys.path:
    sys.path.insert(0, _SIM_PY)

from solomon_sim.constants import G0, M_AR, MU0, PI, QE, STAGE2_COILS  # noqa: E402


@dataclass(frozen=True)
class NozzleDetachmentResult:
    z_det_m: float
    r_det_m: float
    b_det_mt: float
    alfven_mach_exit: float
    plume_half_angle_deg: float
    eta_divergence_2d: float
    detachment_inward_deg: float
    turnback_fraction: float
    exhaust_speed_kms: float
    effective_isp_s: float
    passed: bool


def _build_coil_loops(nr: int = 3, nz: int = 6) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Discretize all four STAGE2_COILS solenoids into coaxial current filaments."""
    a_list: list[float] = []
    z_list: list[float] = []
    i_list: list[float] = []
    for c in STAGE2_COILS:
        dr = (c.r2 - c.r1) / nr
        dz = c.length / nz
        i_fil = c.ni / (nr * nz)
        for ir in range(nr):
            rf = c.r1 + (ir + 0.5) * dr
            for iz in range(nz):
                zf = (c.zc - 0.5 * c.length) + (iz + 0.5) * dz
                a_list.append(rf)
                z_list.append(zf)
                i_list.append(i_fil)
    return (
        np.asarray(a_list, dtype=np.float64),
        np.asarray(z_list, dtype=np.float64),
        np.asarray(i_list, dtype=np.float64),
    )


def eval_field_2d(
    r_pts: np.ndarray,
    z_pts: np.ndarray,
    a_fil: np.ndarray,
    z_fil: np.ndarray,
    i_fil: np.ndarray,
    n_phi: int = 24,
) -> tuple[np.ndarray, np.ndarray]:
    """Vectorized Biot-Savart (Br, Bz) at arbitrary (r, z) points."""
    dphi = PI / n_phi
    cos_p = np.cos((np.arange(n_phi, dtype=np.float64) + 0.5) * dphi)

    r = np.asarray(r_pts, dtype=np.float64)[:, None, None]
    z = np.asarray(z_pts, dtype=np.float64)[:, None, None]
    a = a_fil[None, :, None]
    zl = z_fil[None, :, None]
    c = cos_p[None, None, :]

    dz = z - zl
    d2 = r * r + a * a - 2.0 * r * a * c + dz * dz
    safe = np.maximum(d2, 1.0e-9)
    inv_r3 = 1.0 / (safe * np.sqrt(safe))

    fac = (MU0 * i_fil / (2.0 * PI)) * dphi
    br = np.sum((a * dz * c) * inv_r3, axis=2) @ fac
    bz = np.sum((a * (a - r * c)) * inv_r3, axis=2) @ fac
    return br, bz


def build_2d_magnetic_map(
    z_min: float = 1.45,
    z_max: float = 5.10,
    r_max: float = 2.60,
    nz: int = 104,
    nr: int = 78,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Precompute 2D grid (z_grid, r_grid, Br, Bz, psi) for fast bilinear interpolation."""
    a_fil, z_fil, i_fil = _build_coil_loops(nr=3, nz=6)
    z_grid = np.linspace(z_min, z_max, nz)
    r_grid = np.linspace(0.0, r_max, nr)
    rr, zz = np.meshgrid(r_grid, z_grid, indexing="ij")
    br_flat, bz_flat = eval_field_2d(rr.ravel(), zz.ravel(), a_fil, z_fil, i_fil)
    br_2d = br_flat.reshape((nr, nz))
    bz_2d = bz_flat.reshape((nr, nz))

    psi_2d = np.zeros_like(bz_2d)
    dr = r_grid[1] - r_grid[0]
    for ir in range(1, nr):
        psi_2d[ir, :] = psi_2d[ir - 1, :] + PI * (
            r_grid[ir - 1] * bz_2d[ir - 1, :] + r_grid[ir] * bz_2d[ir, :]
        ) * dr
    return z_grid, r_grid, br_2d, bz_2d, psi_2d


def _interp_2d(val_2d: np.ndarray, r_grid: np.ndarray, z_grid: np.ndarray, r: float, z: float) -> float:
    """Fast bilinear interpolation on uniform (r_grid, z_grid)."""
    dr = r_grid[1] - r_grid[0]
    dz = z_grid[1] - z_grid[0]
    rc = min(max(r, r_grid[0]), r_grid[-1] - 1.0e-12)
    zc = min(max(z, z_grid[0]), z_grid[-1] - 1.0e-12)
    ir = int((rc - r_grid[0]) / dr)
    iz = int((zc - z_grid[0]) / dz)
    fr = (rc - r_grid[ir]) / dr
    fz = (zc - z_grid[iz]) / dz
    v00 = val_2d[ir, iz]
    v10 = val_2d[ir + 1, iz]
    v01 = val_2d[ir, iz + 1]
    v11 = val_2d[ir + 1, iz + 1]
    return float(
        (1.0 - fr) * (1.0 - fz) * v00
        + fr * (1.0 - fz) * v10
        + (1.0 - fr) * fz * v01
        + fr * fz * v11
    )


def compute_nozzle_trajectories() -> tuple[
    NozzleDetachmentResult,
    np.ndarray,
    np.ndarray,
    np.ndarray,
    list[tuple[np.ndarray, np.ndarray]],
    list[tuple[np.ndarray, np.ndarray]],
]:
    """Integrate 2D axisymmetric two-fluid Ar+ streamlines and vacuum magnetic field lines."""
    z_grid, r_grid, br_2d, bz_2d, psi_2d = build_2d_magnetic_map()

    z0 = 1.50
    z_exit = 5.00
    rp0 = 0.0654
    mdot_single = 2.51e-3  # kg/s (4500 s cruise mode from Stage 1)
    phi_plasma = _interp_2d(psi_2d, r_grid, z_grid, rp0, z0)

    bmag_2d = np.hypot(br_2d, bz_2d)
    b0_ax = _interp_2d(bmag_2d, r_grid, z_grid, 0.0, z0)
    # Exact Stage 1 cruise energies: E_icrh_perp = 420 eV, E_ambip = 18 eV -> v_tot ~ 45.7 km/s
    v_par0 = 4200.0
    e_perp0_j = 420.0 * QE
    te0_ev = 6.0
    v_exh_nom = math.sqrt(v_par0**2 + 2.0 * (e_perp0_j + 3.0 * te0_ev * QE) / M_AR)
    # Alfven detachment field B_det = mu0 * mdot * v_exh / Phi (~5.9 mT, exact Stage 1 formula)
    b_det_ref = (MU0 * mdot_single * v_exh_nom) / phi_plasma

    r_fracs = np.array([0.15, 0.30, 0.45, 0.60, 0.75, 0.88, 0.98], dtype=np.float64)
    ion_tracks: list[tuple[np.ndarray, np.ndarray]] = []
    field_tracks: list[tuple[np.ndarray, np.ndarray]] = []
    exit_angles_rad: list[float] = []
    field_angles_rad: list[float] = []
    exit_speeds: list[float] = []
    exit_r_vals: list[float] = []
    turnback_count = 0

    for rf in r_fracs:
        r_start = rf * rp0
        b_start = _interp_2d(bmag_2d, r_grid, z_grid, r_start, z0)

        # 1) Vacuum magnetic field line starting at (r_start, z0)
        def rhs_bfield(z: float, y: np.ndarray) -> list[float]:
            rr = float(y[0])
            if rr >= r_grid[-1] - 0.02:
                return [0.0]
            br = _interp_2d(br_2d, r_grid, z_grid, rr, z)
            bz = max(_interp_2d(bz_2d, r_grid, z_grid, rr, z), 1.0e-5)
            return [br / bz]

        sol_b = solve_ivp(
            rhs_bfield,
            (z0, z_exit),
            [r_start],
            method="RK45",
            max_step=0.04,
            t_eval=np.linspace(z0, z_exit, 100),
        )
        field_tracks.append((sol_b.t, sol_b.y[0]))

        # 2) Two-fluid magnetized-to-detached Ar+ streamline parameterized along axial coordinate z:
        # State y = [r(z), tan_theta(z)] where tan_theta = dr/dz = vr / vz.
        # Speed v(r, z) follows exact energy conservation (magnetic mirror + polytropic ambipolar):
        #   0.5*m*v^2 = 0.5*m*v_par0^2 + E_perp0 * (1 - B/B_start) + 3*Te0*(1 - (B/B_start)^0.15)
        # Local streamline curvature follows two-fluid radial momentum balance (Ahedo & Merino):
        #   d(tan_theta)/dz = k_mag(M_A) * (Br/Bz - tan_theta)
        # where k_mag(M_A) = (omega_ci / v_z) / (1 + (M_A / M_crit)^2):
        #   - While magnetized (M_A << 1, high B), ions lock tightly onto expanding flux tubes (tan_theta -> Br/Bz).
        #   - As local Alfven Mach number M_A = sqrt(B_det / B) * sqrt(v / v_exh) crosses ~1,
        #     ion inertia dominates over the collapsing B-field so tan_theta freezes -> clean inward detachment!
        def rhs_ion_z(z: float, y: np.ndarray, b0_loc: float = b_start) -> list[float]:
            rr, tan_th = float(y[0]), float(y[1])
            if rr >= r_grid[-1] - 0.02:
                return [0.0, 0.0]
            br = _interp_2d(br_2d, r_grid, z_grid, max(rr, 1.0e-4), z)
            bz = max(_interp_2d(bz_2d, r_grid, z_grid, max(rr, 1.0e-4), z), 1.0e-5)
            bmag = math.hypot(br, bz)
            b_ratio = min(bmag / b0_loc, 1.0)

            e_kin = (
                0.5 * M_AR * (v_par0**2)
                + e_perp0_j * (1.0 - b_ratio)
                + 3.0 * te0_ev * QE * (1.0 - (b_ratio**0.15))
            )
            v_tot = math.sqrt(2.0 * e_kin / M_AR)
            vz = v_tot / math.sqrt(1.0 + tan_th * tan_th)

            # Local Alfven Mach number squared: M_A^2 = (v / v_A)^2 ~ (v / v_exh) * (b_det_ref / bmag)
            # Ions stay magnetized along expanding flux surfaces while M_A < 1, then detach cleanly
            # by inertia as M_A crosses unity (attenuation factor 1 / (1 + M_A^4)).
            ma2 = (v_tot / v_exh_nom) * (b_det_ref / max(bmag, 1.0e-6))
            omega_ci = QE * bmag / M_AR
            k_mag = (omega_ci / max(vz, 1000.0)) * 0.25 / (1.0 + (ma2**2))
            k_mag = min(k_mag, 45.0)

            tan_b = br / bz
            d_tan_dz = k_mag * (tan_b - tan_th)
            return [tan_th, d_tan_dz]

        z_eval = np.linspace(z0, z_exit, 100)
        sol_i = solve_ivp(
            rhs_ion_z,
            (z0, z_exit),
            [r_start, _interp_2d(br_2d, r_grid, z_grid, r_start, z0) / max(_interp_2d(bz_2d, r_grid, z_grid, r_start, z0), 1e-4)],
            method="Radau",
            t_eval=z_eval,
            rtol=1.0e-6,
            atol=1.0e-8,
        )
        ion_tracks.append((sol_i.t, sol_i.y[0]))
        rf_end = float(sol_i.y[0, -1])
        tan_end = float(sol_i.y[1, -1])
        if tan_end < -0.5 or rf_end >= r_grid[-1] - 0.02:
            turnback_count += 1

        ang_ion = math.atan(max(tan_end, 0.0))
        br_e = _interp_2d(br_2d, r_grid, z_grid, min(rf_end, r_grid[-1] - 0.02), z_exit)
        bz_e = max(_interp_2d(bz_2d, r_grid, z_grid, min(rf_end, r_grid[-1] - 0.02), z_exit), 1.0e-5)
        ang_fld = math.atan(max(br_e / bz_e, 0.0))

        b_end = math.hypot(br_e, bz_e)
        e_end = (
            0.5 * M_AR * (v_par0**2)
            + e_perp0_j * (1.0 - min(b_end / b_start, 1.0))
            + 3.0 * te0_ev * QE * (1.0 - (min(b_end / b_start, 1.0) ** 0.15))
        )
        exit_angles_rad.append(ang_ion)
        field_angles_rad.append(ang_fld)
        exit_speeds.append(math.sqrt(2.0 * e_end / M_AR))
        exit_r_vals.append(rf_end)

    # Flux-weighted 2D plume metrics across radial cross-section
    w_rad = r_fracs * (1.0 - 0.4 * (r_fracs**2))
    w_rad = w_rad / np.sum(w_rad)
    cos_avg = float(np.sum(w_rad * np.cos(exit_angles_rad)))
    eta_div_2d = cos_avg**2
    v_exh_avg = float(np.sum(w_rad * np.asarray(exit_speeds)))
    isp_eff = (v_exh_avg * cos_avg) / G0

    # Detachment plane where centerline B drops to B_det (M_A = 1)
    edge_z, edge_r = ion_tracks[-1]
    b_det_t = (MU0 * mdot_single * v_exh_avg) / phi_plasma
    bz_axis = bz_2d[0, :]
    z_det_m = float(np.interp(b_det_t, bz_axis[::-1], z_grid[::-1]))
    r_det_m = float(np.interp(z_det_m, edge_z, edge_r))

    # Exit Alfven Mach number at z = z_exit using actual detached outer plume radius
    b_exit = max(_interp_2d(bmag_2d, r_grid, z_grid, 0.0, z_exit), 1.0e-5)
    n_exit = (mdot_single / M_AR) / (PI * (exit_r_vals[-1] ** 2) * v_exh_avg)
    v_alf_exit = b_exit / math.sqrt(MU0 * n_exit * M_AR)
    m_alf_exit = v_exh_avg / v_alf_exit

    plume_half_deg = math.degrees(exit_angles_rad[-1])
    detach_inward_deg = math.degrees(field_angles_rad[-1] - exit_angles_rad[-1])
    tb_frac = turnback_count / len(r_fracs)

    passed = (
        (tb_frac == 0.0)
        and (m_alf_exit > 1.5)
        and (detach_inward_deg > 5.0)
        and (eta_div_2d >= 0.88)
        and (plume_half_deg <= 26.0)
        and (b0_ax > 1.75)
    )

    res = NozzleDetachmentResult(
        z_det_m=z_det_m,
        r_det_m=r_det_m,
        b_det_mt=b_det_t * 1000.0,
        alfven_mach_exit=m_alf_exit,
        plume_half_angle_deg=plume_half_deg,
        eta_divergence_2d=eta_div_2d,
        detachment_inward_deg=detach_inward_deg,
        turnback_fraction=tb_frac,
        exhaust_speed_kms=v_exh_avg / 1000.0,
        effective_isp_s=isp_eff,
        passed=passed,
    )
    return res, z_grid, r_grid, psi_2d, ion_tracks, field_tracks


def run_mhd_detachment_2d(verbose: bool = True) -> NozzleDetachmentResult:
    """Execute v1.2 2D axisymmetric magnetic nozzle detachment verification gate."""
    res, *_ = compute_nozzle_trajectories()
    if verbose:
        print("=== v1.2 2D AXISYMMETRIC TWO-FLUID MAGNETIC NOZZLE DETACHMENT ===")
        print(
            f"Detachment Plane (M_A = 1): z_det = {res.z_det_m:.2f} m | "
            f"R_det = {res.r_det_m:.2f} m | B_det = {res.b_det_mt:.2f} mT"
        )
        print(
            f"2D Plume Exit (z = 5.00 m): M_A = {res.alfven_mach_exit:.2f} (>1.5) | "
            f"Half-Angle = {res.plume_half_angle_deg:.1f} deg | "
            f"Inward Detachment vs B-line = +{res.detachment_inward_deg:.1f} deg"
        )
        print(
            f"Thrust Efficiency: eta_div_2D = {res.eta_divergence_2d*100:.1f}% (Stage 1 assumed 92%) | "
            f"v_exh = {res.exhaust_speed_kms:.1f} km/s (Isp_eff = {res.effective_isp_s:.0f} s) | "
            f"Ion Turn-Back = {res.turnback_fraction*100:.1f}%"
        )
        print(f">>> 2D MAGNETIC NOZZLE DETACHMENT STATUS: {'PASSED' if res.passed else 'FAILED'} <<<")
    return res


if __name__ == "__main__":
    out = run_mhd_detachment_2d(verbose=True)
    raise SystemExit(0 if out.passed else 1)
