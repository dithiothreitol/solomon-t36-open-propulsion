"""WP-3 Pre-CDR 2D Maxwell/Quasi-Static Electromagnetic Solver for SOLOMON-T36 ICRH & Faraday Shield.

Solves two coupled 2D transverse cross-sectional PDEs at f = 0.704 MHz inside the 215 mm warm bore:
1. Magneto-quasi-static vector potential (nabla^2 Az - j*w*mu0*sigma*Az = -mu0*Jz) with exact
   floating-bar current constraints (integral Jz dA = 0 on each of the 24 Mo/W Faraday bars) to
   quantify rotating m=+1 magnetic field transmission, polarization purity, and eddy-current losses.
2. Electro-quasi-static Laplace/Poisson equation (div(eps*grad(phi)) = 0) with the 4.89 kV peak
   ICRH straps, 24 Mo/W Faraday bars, AlN liner (eps_r = 8.9), and plasma boundary to quantify
   capacitive RF sheath electric-field suppression on the AlN inner wall.
"""

import math
from dataclasses import dataclass

import numpy as np
from scipy.sparse import csc_matrix, lil_matrix
from scipy.sparse.linalg import spsolve

PI = math.pi
MU0 = 4.0 * PI * 1.0e-7
EPS0 = 8.8541878e-12


@dataclass(frozen=True)
class EMFaradayResult:
    f_icrh_mhz: float
    b_center_no_shield_mt: float
    b_center_slotted_mt: float
    b_center_solid_mt: float
    mag_transmission_slotted: float
    mag_transmission_solid: float
    rotating_purity_ratio: float
    faraday_eddy_loss_kw: float
    warm_bore_eddy_loss_kw: float
    e_aln_no_shield_kv_m: float
    e_aln_with_shield_kv_m: float
    capacitive_suppression_pct: float
    passed: bool


def _solve_polar_magnetics(
    mode: str,
    n_r: int = 76,
    n_t: int = 288,
    f_hz: float = 703.8e3,
    i_rms: float = 758.0,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, float, float]:
    """Solve 2D complex eddy-current Az(r, theta) in polar coordinates r in [0, 0.215 m].

    Modes:
      - 'none': no Faraday shield (reference unscreened rotating field)
      - 'slotted_24': 24 electrically floating Mo/W axial bars (net axial current = 0 per bar)
      - 'solid': continuous shorted Mo/W cylinder (demonstrates severe screening failure)
    """
    r_bore = 0.215
    omega = 2.0 * PI * f_hz
    # High-temperature Mo conductivity at ~650 K (rho_Mo ~ 1.3e-7 Ohm*m)
    sigma_mo = 7.7e6

    # Non-uniform radial grid clustering resolution around Faraday shield (126-128 mm) and antenna (136 mm)
    r_seg1 = np.linspace(0.0, 0.116, 26, endpoint=False)
    r_seg2 = np.linspace(0.116, 0.148, 28, endpoint=False)
    r_seg3 = np.linspace(0.148, r_bore, n_r - len(r_seg1) - len(r_seg2))
    r = np.concatenate([r_seg1, r_seg2, r_seg3])
    n_r = len(r)
    theta = np.linspace(0.0, 2.0 * PI, n_t, endpoint=False)
    dth = 2.0 * PI / n_t

    # Node indexing: 0 is origin r=0; for ir=1..n_r-2, it=0..n_t-1 -> idx = 1 + (ir-1)*n_t + it
    # Boundary ir=n_r-1 (Ag-Cu warm bore at 215 mm): Az = 0 (perfect RF magnetic containment)
    n_int = 1 + (n_r - 2) * n_t
    n_bars = 24 if mode == "slotted_24" else 0
    n_tot = n_int + n_bars

    # Assign conductivity and bar IDs on interior grid
    sigma_grid = np.zeros((n_r, n_t), dtype=np.float64)
    bar_id_grid = np.full((n_r, n_t), -1, dtype=np.int32)
    cell_area = np.zeros((n_r, n_t), dtype=np.float64)

    for ir in range(1, n_r - 1):
        dr_l = r[ir] - r[ir - 1]
        dr_r = r[ir + 1] - r[ir]
        dr_cell = 0.5 * (dr_l + dr_r)
        cell_area[ir, :] = r[ir] * dr_cell * dth

    if mode == "solid":
        for ir in range(1, n_r - 1):
            if 0.1255 <= r[ir] <= 0.1285:
                sigma_grid[ir, :] = sigma_mo
    elif mode == "slotted_24":
        # 24 Mo/W bars at r in [126, 128] mm, width 18 mm (54% metal coverage, 15.2 mm axial slots)
        # Resolves internal dipole eddy currents across ~6 azimuthal cells per bar at n_t=288
        half_ang = 0.5 * (0.018 / 0.127)
        for ir in range(1, n_r - 1):
            if 0.1255 <= r[ir] <= 0.1285:
                for it in range(n_t):
                    th = theta[it]
                    for k in range(24):
                        th_c = k * (2.0 * PI / 24.0)
                        diff = abs(((th - th_c + PI) % (2.0 * PI)) - PI)
                        if diff <= half_ang:
                            sigma_grid[ir, it] = sigma_mo
                            bar_id_grid[ir, it] = k
                            break

    # External 2-phase quadrature ICRH current source Jz at r=136 mm (4 axial straps)
    # Phase A (0 deg: +I, 180 deg: -I), Phase B (90 deg: +jI, 270 deg: -jI) -> pure m=+1 rotating field!
    jz_ext = np.zeros((n_r, n_t), dtype=np.complex128)
    strap_specs = (
        (0.0, i_rms + 0.0j),
        (0.5 * PI, 1.0j * i_rms),
        (PI, -i_rms + 0.0j),
        (1.5 * PI, -1.0j * i_rms),
    )
    ir_ant = int(np.argmin(np.abs(r - 0.136)))
    half_strap = 0.5 * (0.028 / 0.136)
    for th_s, cur_s in strap_specs:
        mask_t = np.abs(((theta - th_s + PI) % (2.0 * PI)) - PI) <= half_strap
        area_s = float(np.sum(cell_area[ir_ant, mask_t]))
        jz_ext[ir_ant, mask_t] = cur_s / max(area_s, 1.0e-12)

    # Assemble sparse complex finite-volume matrix for -nabla^2 Az + j*w*mu0*sigma*Az + mu0*sigma*V_k = mu0*Jz
    mat = lil_matrix((n_tot, n_tot), dtype=np.complex128)
    rhs = np.zeros(n_tot, dtype=np.complex128)

    # Origin cell r=0 (finite-volume balance over disk of radius r[1]/2)
    r_half = 0.5 * r[1]
    flux_c = (r_half * dth) / r[1]
    mat[0, 0] = n_t * flux_c
    for it in range(n_t):
        mat[0, 1 + it] = -flux_c
    rhs[0] = 0.0j

    # Interior rings ir = 1 .. n_r - 2
    for ir in range(1, n_r - 1):
        dr_l = r[ir] - r[ir - 1]
        dr_r = r[ir + 1] - r[ir]
        r_l = 0.5 * (r[ir] + r[ir - 1])
        r_r = 0.5 * (r[ir] + r[ir + 1])
        dr_cell = 0.5 * (dr_l + dr_r)

        c_l = (r_l * dth) / dr_l
        c_r = (r_r * dth) / dr_r
        c_th = dr_cell / (r[ir] * dth)

        for it in range(n_t):
            idx = 1 + (ir - 1) * n_t + it
            area = cell_area[ir, it]
            sig = sigma_grid[ir, it]
            diag = c_l + c_r + 2.0 * c_th + 1.0j * omega * MU0 * sig * area
            mat[idx, idx] = diag

            # Radial inner neighbor
            if ir == 1:
                mat[idx, 0] = -c_l
            else:
                mat[idx, 1 + (ir - 2) * n_t + it] = -c_l

            # Radial outer neighbor (Dirichlet Az=0 at ir=n_r-1)
            if ir < n_r - 2:
                mat[idx, 1 + ir * n_t + it] = -c_r

            # Azimuthal periodic neighbors
            it_m = (it - 1) % n_t
            it_p = (it + 1) % n_t
            mat[idx, 1 + (ir - 1) * n_t + it_m] = -c_th
            mat[idx, 1 + (ir - 1) * n_t + it_p] = -c_th

            rhs[idx] = MU0 * jz_ext[ir, it] * area

            # Floating bar constraint: J_ind = -sigma*(j*w*Az + dphi_k/dz) -> integral J_ind dA = 0
            bid = bar_id_grid[ir, it]
            if bid >= 0:
                b_row = n_int + bid
                mat[idx, b_row] = MU0 * sig * area
                mat[b_row, idx] = 1.0j * omega * sig * area
                mat[b_row, b_row] += sig * area

    sol = spsolve(csc_matrix(mat), rhs)
    az = np.zeros((n_r, n_t), dtype=np.complex128)
    az[0, :] = sol[0]
    for ir in range(1, n_r - 1):
        az[ir, :] = sol[1 + (ir - 1) * n_t : 1 + ir * n_t]
    v_bars = sol[n_int:] if n_bars > 0 else np.zeros(0, dtype=np.complex128)

    # Compute eddy current ohmic losses in Faraday shield (L = 0.60 m)
    p_faraday_w = 0.0
    if mode in ("slotted_24", "solid"):
        for ir in range(1, n_r - 1):
            for it in range(n_t):
                sig = sigma_grid[ir, it]
                if sig <= 0.0:
                    continue
                bid = bar_id_grid[ir, it]
                v_k = v_bars[bid] if bid >= 0 else 0.0j
                jz_ind = -sig * (1.0j * omega * az[ir, it] + v_k)
                # Time-averaged ohmic power per unit length: (|Jz_rms|^2 / sigma) * dA
                # Since i_rms is RMS phasor, |Jz|^2 / sigma gives exact RMS power!
                p_faraday_w += (abs(jz_ind) ** 2 / sig) * cell_area[ir, it] * 0.60

    # Compute warm-bore RF eddy loss from tangential H_theta at r = r_bore (L = 0.65 m, Ag-Cu @ 380 K)
    # B_theta = -dAz/dr at r = r_bore -> H_theta = B_theta / mu0
    dr_wall = r[-1] - r[-2]
    b_th_wall = -(az[-1, :] - az[-2, :]) / dr_wall
    h_th_wall = b_th_wall / MU0
    rho_ag_cu = 2.0e-8
    delta_ag = math.sqrt(rho_ag_cu / (PI * f_hz * MU0))
    rs_ag = rho_ag_cu / delta_ag
    # RMS power on bore: Rs * integral(|H_th_rms|^2 * R_bore dtheta) * L_bore
    p_bore_w = float(rs_ag * np.sum(np.abs(h_th_wall) ** 2) * r_bore * dth * 0.65)

    return r, theta, az, p_faraday_w, p_bore_w


def _extract_center_b_components(r: np.ndarray, theta: np.ndarray, az: np.ndarray) -> tuple[float, float]:
    """Extract complex rotating m=+1 and m=-1 transverse magnetic field magnitude at r -> 0."""
    # Near origin: Az(r, th) ~ -r * (By*cos(th) - Bx*sin(th))
    # Therefore Bx = (1/r)*dAz/dth, By = -dAz/dr evaluated at first ring r[1]
    r1 = r[1]
    az1 = az[1, :]
    cos_t = np.cos(theta)
    sin_t = np.sin(theta)
    # Least-squares dipole fit Az(r1, th) = r1 * (a*cos(th) + b*sin(th)) -> By = -a, Bx = b
    a_coef = (2.0 / len(theta)) * np.sum(az1 * cos_t) / r1
    b_coef = (2.0 / len(theta)) * np.sum(az1 * sin_t) / r1
    bx = b_coef
    by = -a_coef
    # Circularly polarized components B+ = (Bx - j*By)/sqrt(2), B- = (Bx + j*By)/sqrt(2)
    b_plus = abs(bx - 1.0j * by) / math.sqrt(2.0)
    b_minus = abs(bx + 1.0j * by) / math.sqrt(2.0)
    b_mag = math.sqrt(abs(bx) ** 2 + abs(by) ** 2)
    purity = max(b_plus, b_minus) / max(min(b_plus, b_minus), 1.0e-12)
    return b_mag, purity


def _solve_polar_electrostatics(
    with_shield: bool,
    n_t: int = 288,
    v_peak: float = 4890.0,
) -> float:
    """Solve 2D Laplace div(eps_r grad(phi)) = 0 to compute peak E-field on AlN inner wall (115 mm)."""
    r_plasma = 0.0654
    r_bore = 0.215

    r_seg1 = np.linspace(r_plasma, 0.114, 18, endpoint=False)
    r_seg2 = np.linspace(0.114, 0.146, 36, endpoint=False)
    r_seg3 = np.linspace(0.146, r_bore, 18)
    r = np.concatenate([r_seg1, r_seg2, r_seg3])
    n_r = len(r)
    theta = np.linspace(0.0, 2.0 * PI, n_t, endpoint=False)
    dth = 2.0 * PI / n_t

    # Relative permittivity: AlN liner (115-120 mm, eps_r=8.9), Si3N4 shroud (120-126 mm, eps_r=7.5)
    eps_r = np.ones(n_r, dtype=np.float64)
    for ir in range(n_r):
        if 0.115 <= r[ir] <= 0.120:
            eps_r[ir] = 8.9
        elif 0.120 < r[ir] <= 0.126:
            eps_r[ir] = 7.5

    # Dirichlet boundaries: plasma (r=r_plasma, phi=0), warm bore (r=r_bore, phi=0),
    # 4 ICRH antenna straps at r=136 mm (worst-case instant: Phase A +/- V_peak, Phase B 0),
    # and 24 grounded Mo/W Faraday shield bars at r=127 mm when with_shield=True
    fixed = np.zeros((n_r, n_t), dtype=bool)
    val = np.zeros((n_r, n_t), dtype=np.float64)
    fixed[0, :] = True
    fixed[-1, :] = True

    ir_ant = int(np.argmin(np.abs(r - 0.136)))
    half_strap = 0.5 * (0.028 / 0.136)
    for th_s, v_s in ((0.0, v_peak), (PI, -v_peak), (0.5 * PI, 0.0), (1.5 * PI, 0.0)):
        m = np.abs(((theta - th_s + PI) % (2.0 * PI)) - PI) <= half_strap
        fixed[ir_ant, m] = True
        val[ir_ant, m] = v_s

    if with_shield:
        # 24 longitudinal Mo/W bars at r in [126, 128] mm (18 mm wide bars, 54% capacitive shadow)
        half_bar = 0.5 * (0.018 / 0.127)
        for ir in range(1, n_r - 1):
            if 0.126 <= r[ir] <= 0.1285:
                for it in range(n_t):
                    th = theta[it]
                    for k in range(24):
                        th_c = k * (2.0 * PI / 24.0)
                        if abs(((th - th_c + PI) % (2.0 * PI)) - PI) <= half_bar:
                            fixed[ir, it] = True
                            val[ir, it] = 0.0
                            break

    n_tot = n_r * n_t
    mat = lil_matrix((n_tot, n_tot), dtype=np.float64)
    rhs = np.zeros(n_tot, dtype=np.float64)

    for ir in range(n_r):
        for it in range(n_t):
            idx = ir * n_t + it
            if fixed[ir, it]:
                mat[idx, idx] = 1.0
                rhs[idx] = val[ir, it]
                continue
            dr_l = r[ir] - r[ir - 1]
            dr_r = r[ir + 1] - r[ir]
            r_l = 0.5 * (r[ir] + r[ir - 1])
            r_r = 0.5 * (r[ir] + r[ir + 1])
            dr_c = 0.5 * (dr_l + dr_r)
            e_l = 0.5 * (eps_r[ir] + eps_r[ir - 1])
            e_r = 0.5 * (eps_r[ir] + eps_r[ir + 1])

            c_l = e_l * (r_l * dth) / dr_l
            c_r = e_r * (r_r * dth) / dr_r
            c_t = eps_r[ir] * dr_c / (r[ir] * dth)

            mat[idx, idx] = c_l + c_r + 2.0 * c_t
            mat[idx, (ir - 1) * n_t + it] = -c_l
            mat[idx, (ir + 1) * n_t + it] = -c_r
            mat[idx, ir * n_t + ((it - 1) % n_t)] = -c_t
            mat[idx, ir * n_t + ((it + 1) % n_t)] = -c_t

    phi = spsolve(csc_matrix(mat), rhs).reshape(n_r, n_t)

    # Evaluate peak electric field magnitude on plasma-facing AlN inner wall (r = 115 mm)
    ir_aln = int(np.argmin(np.abs(r - 0.115)))
    e_r_wall = -(phi[ir_aln, :] - phi[ir_aln - 1, :]) / (r[ir_aln] - r[ir_aln - 1])
    e_t_wall = -(np.roll(phi[ir_aln, :], -1) - np.roll(phi[ir_aln, :], 1)) / (2.0 * r[ir_aln] * dth)
    e_mag_peak = float(np.max(np.sqrt(e_r_wall**2 + e_t_wall**2)))
    return e_mag_peak / 1000.0  # kV/m


def run_em_icrh_faraday(verbose: bool = True) -> EMFaradayResult:
    """Execute WP-3 2D Maxwell electromagnetic verification of the ICRH Faraday shield."""
    r0, th0, az_none, _, _ = _solve_polar_magnetics("none")
    r1, th1, az_slot, p_far_slot, p_bore_slot = _solve_polar_magnetics("slotted_24")
    r2, th2, az_solid, _, _ = _solve_polar_magnetics("solid")

    b_none, _ = _extract_center_b_components(r0, th0, az_none)
    b_slot, purity = _extract_center_b_components(r1, th1, az_slot)
    b_solid, _ = _extract_center_b_components(r2, th2, az_solid)

    t_slot = b_slot / b_none
    t_solid = b_solid / b_none

    e_no_shield = _solve_polar_electrostatics(with_shield=False)
    e_with_shield = _solve_polar_electrostatics(with_shield=True)
    suppression_pct = (1.0 - e_with_shield / e_no_shield) * 100.0

    passed = (
        (t_slot >= 0.90)
        and (t_solid <= 0.15)
        and (purity >= 50.0)
        and (suppression_pct >= 85.0)
        and (p_bore_slot / 1000.0 <= 2.0)
    )

    if verbose:
        print("=== PRE-CDR WP-3: 2D MAXWELL ICRH & 24-BAR FARADAY SHIELD SOLVER (0.704 MHz) ===")
        print(
            f"Rotating B_perp at axis: Unshielded={b_none*1e3:.2f} mT | "
            f"24-bar Slotted={b_slot*1e3:.2f} mT (Transmission={t_slot*100:.1f}%) | "
            f"Solid Cylinder={b_solid*1e3:.2f} mT (Transmission={t_solid*100:.1f}%)"
        )
        print(
            f"Polarization purity |B+|/|B-| = {purity:.1f}x | "
            f"24-bar Faraday eddy loss = {p_far_slot/1000.0:.1f} kW | "
            f"Ag-Cu Warm Bore eddy loss = {p_bore_slot/1000.0:.2f} kW"
        )
        print(
            f"Capacitive E-field at AlN inner wall (115 mm): Unshielded={e_no_shield:.1f} kV/m -> "
            f"With 24-bar Faraday Shield={e_with_shield:.1f} kV/m (Suppression={suppression_pct:.1f}%)"
        )
        status = "PASSED" if passed else "FAILED"
        print(f">>> WP-3 EM FARADAY SHIELD STATUS: {status} <<<")

    return EMFaradayResult(
        f_icrh_mhz=0.7038,
        b_center_no_shield_mt=b_none * 1000.0,
        b_center_slotted_mt=b_slot * 1000.0,
        b_center_solid_mt=b_solid * 1000.0,
        mag_transmission_slotted=t_slot,
        mag_transmission_solid=t_solid,
        rotating_purity_ratio=purity,
        faraday_eddy_loss_kw=p_far_slot / 1000.0,
        warm_bore_eddy_loss_kw=p_bore_slot / 1000.0,
        e_aln_no_shield_kv_m=e_no_shield,
        e_aln_with_shield_kv_m=e_with_shield,
        capacitive_suppression_pct=suppression_pct,
        passed=passed,
    )


if __name__ == "__main__":
    res = run_em_icrh_faraday(verbose=True)
    raise SystemExit(0 if res.passed else 1)
