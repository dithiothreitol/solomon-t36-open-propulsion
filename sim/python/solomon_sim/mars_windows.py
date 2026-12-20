"""3D JPL ephemeris low-thrust Mars round-trip optimizer for 2033, 2035, 2037, and 2039 windows.

Uses NASA JPL Standish (J2000.0) mean orbital elements and secular rates for full 3D
eccentric, inclined Earth and Mars trajectories. Solves exact 3D continuous-thrust
burn-coast-burn (burn1 -> coast -> burn2) rendezvous with scalar-accelerated RK4 inside
scipy.optimize.least_squares and verifies every leg independently with 8th-order adaptive
DOP853 integration.
"""

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
import math
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import least_squares

from .constants import AU_M, G0, MU_SUN, PI

# NASA JPL Standish (1992/2006) J2000.0 Keplerian elements (valid 1800 to 2050 AD)
EARTH_J2000 = (
    (1.00000261, 0.01671123, -0.00001531, 100.46457166, 102.93768193, 0.0),
    (0.00000562, -0.00004392, -0.01294668, 35999.37244981, 0.32327364, 0.0),
)
MARS_J2000 = (
    (1.52371034, 0.09339410, 1.84969142, -4.55343205, -23.94362959, 49.55953891),
    (0.00001847, 0.00007882, -0.00813131, 19140.30268499, 0.44441088, -0.29257343),
)

J2000_UTC = datetime(2000, 1, 1, 12, 0, 0, tzinfo=timezone.utc)


def datetime_to_jd(dt: datetime) -> float:
    """Convert UTC datetime to Julian Date."""
    return 2451545.0 + (dt - J2000_UTC).total_seconds() / 86400.0


def jd_to_iso(jd: float) -> str:
    """Convert Julian Date to YYYY-MM-DD UTC string."""
    return (J2000_UTC + timedelta(days=(jd - 2451545.0))).strftime("%Y-%m-%d")


def planet_state_j2000(
    jd: float, elem_table: tuple[tuple[float, ...], tuple[float, ...]]
) -> tuple[tuple[float, float, float], tuple[float, float, float]]:
    """Compute heliocentric J2000 ecliptic position [m] and velocity [m/s] from JPL elements."""
    t_cent = (jd - 2451545.0) / 36525.0
    e0, ed = elem_table
    a = (e0[0] + ed[0] * t_cent) * AU_M
    ecc = e0[1] + ed[1] * t_cent
    inc = math.radians(e0[2] + ed[2] * t_cent)
    lon = math.radians((e0[3] + ed[3] * t_cent) % 360.0)
    w_bar = math.radians((e0[4] + ed[4] * t_cent) % 360.0)
    omega = math.radians((e0[5] + ed[5] * t_cent) % 360.0)
    arg_p = w_bar - omega

    m_anom = (lon - w_bar + PI) % (2.0 * PI) - PI
    e_anom = m_anom + ecc * math.sin(m_anom)
    for _ in range(10):
        step = (e_anom - ecc * math.sin(e_anom) - m_anom) / (1.0 - ecc * math.cos(e_anom))
        e_anom -= step
        if abs(step) < 1.0e-13:
            break

    cos_e = math.cos(e_anom)
    sin_e = math.sin(e_anom)
    fac = math.sqrt(1.0 - ecc * ecc)
    r_orb = a * (1.0 - ecc * cos_e)
    n_mean = math.sqrt(MU_SUN / (a**3))

    xp = a * (cos_e - ecc)
    yp = a * fac * sin_e
    vxp = -(a * n_mean * a / r_orb) * sin_e
    vyp = (a * n_mean * a / r_orb) * fac * cos_e

    c_o, s_o = math.cos(omega), math.sin(omega)
    c_w, s_w = math.cos(arg_p), math.sin(arg_p)
    c_i, s_i = math.cos(inc), math.sin(inc)

    px = c_w * c_o - s_w * s_o * c_i
    py = c_w * s_o + s_w * c_o * c_i
    pz = s_w * s_i
    qx = -s_w * c_o - c_w * s_o * c_i
    qy = -s_w * s_o + c_w * c_o * c_i
    qz = c_w * s_i

    return (
        (px * xp + qx * yp, py * xp + qy * yp, pz * xp + qz * yp),
        (px * vxp + qx * vyp, py * vxp + qy * vyp, pz * vxp + qz * vyp),
    )


def _accel_rtn(
    rx: float,
    ry: float,
    rz: float,
    vx: float,
    vy: float,
    vz: float,
    m: float,
    f_thrust: float,
    alpha: float,
    beta: float,
) -> tuple[float, float, float]:
    """Pure-scalar 3D two-body gravity plus RTN thrust acceleration."""
    r2 = rx * rx + ry * ry + rz * rz
    r_inv = 1.0 / math.sqrt(r2)
    g_fac = -MU_SUN * r_inv / r2
    if f_thrust == 0.0:
        return (g_fac * rx, g_fac * ry, g_fac * rz)

    rhx, rhy, rhz = rx * r_inv, ry * r_inv, rz * r_inv
    hx = ry * vz - rz * vy
    hy = rz * vx - rx * vz
    hz = rx * vy - ry * vx
    h_inv = 1.0 / math.sqrt(hx * hx + hy * hy + hz * hz)
    nhx, nhy, nhz = hx * h_inv, hy * h_inv, hz * h_inv
    thx = nhy * rhz - nhz * rhy
    thy = nhz * rhx - nhx * rhz
    thz = nhx * rhy - nhy * rhx

    ca, sa = math.cos(alpha), math.sin(alpha)
    cb, sb = math.cos(beta), math.sin(beta)
    acc = f_thrust / m
    a_r = acc * cb * sa
    a_t = acc * cb * ca
    a_n = acc * sb
    return (
        g_fac * rx + a_r * rhx + a_t * thx + a_n * nhx,
        g_fac * ry + a_r * rhy + a_t * thy + a_n * nhy,
        g_fac * rz + a_r * rhz + a_t * thz + a_n * nhz,
    )


def _propagate_arc_rk4(
    r0: tuple[float, float, float],
    v0: tuple[float, float, float],
    m0: float,
    dur_s: float,
    f_thrust: float,
    mdot: float,
    a0: float,
    a1: float,
    beta: float,
    n_steps: int,
) -> tuple[tuple[float, float, float], tuple[float, float, float], float]:
    """Propagate a single burn or coast arc via fixed-step scalar RK4."""
    if dur_s <= 1.0:
        return r0, v0, m0
    dt = dur_s / n_steps
    half_dt = 0.5 * dt
    sixth_dt = dt / 6.0
    ds = 2.0 / n_steps
    half_ds = 0.5 * ds

    rx, ry, rz = r0
    vx, vy, vz = v0
    m = m0
    s = -1.0
    for _ in range(n_steps):
        k1vx, k1vy, k1vz = _accel_rtn(rx, ry, rz, vx, vy, vz, m, f_thrust, a0 + a1 * s, beta)
        m2 = m - mdot * half_dt
        s2 = s + half_ds
        rx2, ry2, rz2 = rx + half_dt * vx, ry + half_dt * vy, rz + half_dt * vz
        vx2, vy2, vz2 = vx + half_dt * k1vx, vy + half_dt * k1vy, vz + half_dt * k1vz
        k2vx, k2vy, k2vz = _accel_rtn(rx2, ry2, rz2, vx2, vy2, vz2, m2, f_thrust, a0 + a1 * s2, beta)

        rx3, ry3, rz3 = rx + half_dt * vx2, ry + half_dt * vy2, rz + half_dt * vz2
        vx3, vy3, vz3 = vx + half_dt * k2vx, vy + half_dt * k2vy, vz + half_dt * k2vz
        k3vx, k3vy, k3vz = _accel_rtn(rx3, ry3, rz3, vx3, vy3, vz3, m2, f_thrust, a0 + a1 * s2, beta)

        m4 = m - mdot * dt
        s4 = s + ds
        rx4, ry4, rz4 = rx + dt * vx3, ry + dt * vy3, rz + dt * vz3
        vx4, vy4, vz4 = vx + dt * k3vx, vy + dt * k3vy, vz + dt * k3vz
        k4vx, k4vy, k4vz = _accel_rtn(rx4, ry4, rz4, vx4, vy4, vz4, m4, f_thrust, a0 + a1 * s4, beta)

        rx += sixth_dt * (vx + 2.0 * vx2 + 2.0 * vx3 + vx4)
        ry += sixth_dt * (vy + 2.0 * vy2 + 2.0 * vy3 + vy4)
        rz += sixth_dt * (vz + 2.0 * vz2 + 2.0 * vz3 + vz4)
        vx += sixth_dt * (k1vx + 2.0 * k2vx + 2.0 * k3vx + k4vx)
        vy += sixth_dt * (k1vy + 2.0 * k2vy + 2.0 * k3vy + k4vy)
        vz += sixth_dt * (k1vz + 2.0 * k2vz + 2.0 * k3vz + k4vz)
        m = m4
        s = s4
    return (rx, ry, rz), (vx, vy, vz), m


def _propagate_bcb_rk4(
    r0: tuple[float, float, float],
    v0: tuple[float, float, float],
    m0_kg: float,
    f_thrust: float,
    isp_s: float,
    tof_days: float,
    ctrl: np.ndarray,
    n_burn: int = 36,
) -> tuple[tuple[float, float, float], tuple[float, float, float], float]:
    """Propagate 3-arc burn1 -> coast -> burn2 trajectory."""
    a10, a11, b1, a20, a21, b2, f_b1, f_b2 = [float(x) for x in ctrl]
    t_tot = tof_days * 86400.0
    mdot = f_thrust / (isp_s * G0)
    t1 = f_b1 * t_tot
    t2 = f_b2 * t_tot
    tc = max(t_tot - t1 - t2, 0.0)
    n_coast = max(n_burn // 2, 16)

    r1, v1, m1 = _propagate_arc_rk4(r0, v0, m0_kg, t1, f_thrust, mdot, a10, a11, b1, n_burn)
    rc, vc, mc = _propagate_arc_rk4(r1, v1, m1, tc, 0.0, 0.0, 0.0, 0.0, 0.0, n_coast)
    rf, vf, mf = _propagate_arc_rk4(rc, vc, mc, t2, f_thrust, mdot, a20, a21, b2, n_burn)
    return rf, vf, mf


def _verify_bcb_dop853(
    r0: tuple[float, float, float],
    v0: tuple[float, float, float],
    m0_kg: float,
    f_thrust: float,
    isp_s: float,
    tof_days: float,
    ctrl: np.ndarray,
) -> tuple[np.ndarray, np.ndarray, float]:
    """Independent 8th-order adaptive DOP853 verification of the 3-arc burn-coast-burn leg."""
    a10, a11, b1, a20, a21, b2, f_b1, f_b2 = [float(x) for x in ctrl]
    t_tot = tof_days * 86400.0
    mdot = f_thrust / (isp_s * G0)
    t1 = f_b1 * t_tot
    t2 = f_b2 * t_tot
    tc = max(t_tot - t1 - t2, 0.0)

    def run_arc(y_init: np.ndarray, dur: float, ft: float, md: float, a0: float, a1: float, bt: float) -> np.ndarray:
        if dur <= 1.0:
            return y_init

        def rhs(t: float, y: np.ndarray) -> list[float]:
            s = 2.0 * (t / dur) - 1.0
            ax, ay, az = _accel_rtn(y[0], y[1], y[2], y[3], y[4], y[5], y[6], ft, a0 + a1 * s, bt)
            return [y[3], y[4], y[5], ax, ay, az, -md]

        sol = solve_ivp(rhs, (0.0, dur), y_init, method="DOP853", rtol=1.0e-10, atol=1.0e-12)
        return sol.y[:, -1]

    y = np.array([r0[0], r0[1], r0[2], v0[0], v0[1], v0[2], m0_kg], dtype=np.float64)
    y = run_arc(y, t1, f_thrust, mdot, a10, a11, b1)
    y = run_arc(y, tc, 0.0, 0.0, 0.0, 0.0, 0.0)
    y = run_arc(y, t2, f_thrust, mdot, a20, a21, b2)
    return y[:3], y[3:6], float(y[6])


def _solve_bcb_bvp(
    jd_dep: float,
    tof_days: float,
    m0_kg: float,
    f_thrust: float,
    isp_s: float,
    dep_body: tuple[tuple[float, ...], tuple[float, ...]],
    arr_body: tuple[tuple[float, ...], tuple[float, ...]],
    guesses: tuple[np.ndarray, ...],
) -> tuple[np.ndarray, float, float, float, float] | None:
    """Solve 6-DOF 3D burn-coast-burn rendezvous BVP and verify independently with DOP853."""
    r0, v0 = planet_state_j2000(jd_dep, dep_body)
    rt, vt = planet_state_j2000(jd_dep + tof_days, arr_body)

    lb = np.array([-2.0 * PI, -3.0, -1.0, -2.0 * PI, -3.0, -1.0, 0.08, 0.08], dtype=np.float64)
    ub = np.array([2.0 * PI, 3.0, 1.0, 2.0 * PI, 3.0, 1.0, 0.92, 0.92], dtype=np.float64)

    def make_res(n_b: int):
        def residuals(ctrl: np.ndarray) -> np.ndarray:
            c = ctrl.copy()
            sum_f = c[6] + c[7]
            over = max(sum_f - 1.0, 0.0)
            if sum_f > 1.0:
                c[6] /= sum_f
                c[7] /= sum_f
            rf, vf, _ = _propagate_bcb_rk4(r0, v0, m0_kg, f_thrust, isp_s, tof_days, c, n_burn=n_b)
            return np.array(
                [
                    (rf[0] - rt[0]) / 1.0e8,
                    (rf[1] - rt[1]) / 1.0e8,
                    (rf[2] - rt[2]) / 1.0e8,
                    (vf[0] - vt[0]) / 100.0,
                    (vf[1] - vt[1]) / 100.0,
                    (vf[2] - vt[2]) / 100.0,
                    over * 20.0,
                ],
                dtype=np.float64,
            )

        return residuals

    best_res: tuple[np.ndarray, float, float, float, float] | None = None
    for g in guesses:
        x_init = np.clip(g, lb + 1.0e-3, ub - 1.0e-3)
        res1 = least_squares(make_res(24), x_init, bounds=(lb, ub), max_nfev=140)
        if res1.x[6] + res1.x[7] > 1.0 or float(np.linalg.norm(res1.fun[:6])) > 0.05:
            continue
        res2 = least_squares(make_res(80), res1.x, bounds=(lb, ub), max_nfev=35)
        if res2.x[6] + res2.x[7] > 1.0 or float(np.linalg.norm(res2.fun[:6])) > 0.02:
            continue
        rf_v, vf_v, mf = _verify_bcb_dop853(r0, v0, m0_kg, f_thrust, isp_s, tof_days, res2.x)
        pos_err_km = float(np.linalg.norm(rf_v - np.array(rt))) / 1000.0
        vel_err_ms = float(np.linalg.norm(vf_v - np.array(vt)))
        if pos_err_km <= 2000.0 and vel_err_ms <= 50.0:
            if best_res is None or mf > best_res[1]:
                best_res = (res2.x, mf, float(res2.x[6] + res2.x[7]), pos_err_km, vel_err_ms)
    return best_res


@dataclass(frozen=True)
class MarsWindowSolution:
    year: int
    mission_class: str  # 'conjunction' or 'opposition_40d'
    opposition_utc: str
    dep_earth_utc: str
    arr_mars_utc: str
    dep_mars_utc: str
    arr_earth_utc: str
    mars_r_arr_au: float
    out_days: int
    stay_days: int
    ret_days: int
    total_days: int
    out_duty: float
    ret_duty: float
    out_isp_s: float
    ret_isp_s: float
    out_prop_t: float
    mars_ops_prop_t: float
    ret_prop_t: float
    reserve_argon_t: float
    out_pos_err_km: float
    out_vel_err_ms: float
    ret_pos_err_km: float
    ret_vel_err_ms: float
    closed: bool


def _find_window_opposition_jd(launch_year: int) -> float:
    """Find Earth-Mars opposition JD associated with a launch year (handles Jan 2040 for 2039)."""
    jd_start = datetime_to_jd(datetime(launch_year, 3, 1, tzinfo=timezone.utc))
    best_jd = jd_start
    best_diff = 999.0
    for d in range(0, 420, 1):
        jd = jd_start + d
        re, _ = planet_state_j2000(jd, EARTH_J2000)
        rm, _ = planet_state_j2000(jd, MARS_J2000)
        diff = abs(((math.atan2(rm[1], rm[0]) - math.atan2(re[1], re[0]) + PI) % (2.0 * PI)) - PI)
        if diff < best_diff:
            best_diff = diff
            best_jd = jd
    return best_jd


_OUT_GUESSES = (np.array([0.85, 0.0, 0.0, -1.45, 0.0, 0.0, 0.45, 0.45], dtype=np.float64),)
_RET_GUESSES = (
    np.array([-2.0, 0.0, 0.0, -1.52, 0.0, 0.0, 0.38, 0.33], dtype=np.float64),
    np.array([-2.2, 0.0, 0.0, 2.2, 0.0, 0.0, 0.45, 0.45], dtype=np.float64),
    np.array([3.14, 0.0, 0.0, 3.14, 0.0, 0.0, 0.45, 0.45], dtype=np.float64),
    np.array([-3.14, 0.0, 0.0, 0.5, 0.0, 0.0, 0.45, 0.45], dtype=np.float64),
)


def solve_conjunction_window(
    year: int,
    next_opp_year: int,
    out_days: int,
    m0_heeo_t: float = 440.4,
    m_dry_t: float = 162.4,
    mars_ops_t: float = 8.0,
) -> MarsWindowSolution:
    """Solve NASA DRA 5.0 Conjunction-Class 3D JPL round trip for a synodic opportunity."""
    jd_opp = _find_window_opposition_jd(year)
    jd_nopp = _find_window_opposition_jd(next_opp_year)
    jd_dep = jd_opp - 95.0

    out_res = _solve_bcb_bvp(
        jd_dep, out_days, m0_heeo_t * 1000.0, 442.8, 4500.0, EARTH_J2000, MARS_J2000, _OUT_GUESSES
    )
    assert out_res is not None, f"Outbound failed for {year}"
    _, m_arr_kg, o_duty, o_perr, o_verr = out_res
    m_arr_t = m_arr_kg / 1000.0
    m_ret0_t = m_arr_t - mars_ops_t
    jd_arr = jd_dep + out_days

    ret_days = 175
    jd_ret = jd_nopp - 110.0
    stay_days = int(round(jd_ret - jd_arr))
    ret_res = _solve_bcb_bvp(
        jd_ret, ret_days, m_ret0_t * 1000.0, 406.0, 5000.0, MARS_J2000, EARTH_J2000, _RET_GUESSES
    )
    assert ret_res is not None, f"Conjunction return failed for {year}"
    _, m_end_kg, r_duty, r_perr, r_verr = ret_res
    m_end_t = m_end_kg / 1000.0
    reserve_t = m_end_t - m_dry_t

    rm_arr, _ = planet_state_j2000(jd_arr, MARS_J2000)
    r_arr_au = math.sqrt(rm_arr[0] ** 2 + rm_arr[1] ** 2 + rm_arr[2] ** 2) / AU_M
    return MarsWindowSolution(
        year=year,
        mission_class="conjunction",
        opposition_utc=jd_to_iso(jd_opp),
        dep_earth_utc=jd_to_iso(jd_dep),
        arr_mars_utc=jd_to_iso(jd_arr),
        dep_mars_utc=jd_to_iso(jd_ret),
        arr_earth_utc=jd_to_iso(jd_ret + ret_days),
        mars_r_arr_au=r_arr_au,
        out_days=out_days,
        stay_days=stay_days,
        ret_days=ret_days,
        total_days=out_days + stay_days + ret_days,
        out_duty=o_duty,
        ret_duty=r_duty,
        out_isp_s=4500.0,
        ret_isp_s=5000.0,
        out_prop_t=m0_heeo_t - m_arr_t,
        mars_ops_prop_t=mars_ops_t,
        ret_prop_t=m_ret0_t - m_end_t,
        reserve_argon_t=reserve_t,
        out_pos_err_km=o_perr,
        out_vel_err_ms=o_verr,
        ret_pos_err_km=r_perr,
        ret_vel_err_ms=r_verr,
        closed=(reserve_t > 5.0),
    )


def solve_short_stay_opposition_window(
    year: int,
    out_days: int,
    ret_days: int,
    ret_isp_s: float,
    ret_thrust_n: float,
    m0_heeo_t: float = 440.4,
    m_dry_t: float = 162.4,
    stay_days: int = 40,
    mars_ops_t: float = 8.0,
) -> MarsWindowSolution:
    """Solve Short-Stay (40-day) Opposition-Class 3D JPL round trip for perihelic windows."""
    jd_opp = _find_window_opposition_jd(year)
    jd_dep = jd_opp - 95.0

    out_res = _solve_bcb_bvp(
        jd_dep, out_days, m0_heeo_t * 1000.0, 442.8, 4500.0, EARTH_J2000, MARS_J2000, _OUT_GUESSES
    )
    assert out_res is not None, f"Opposition outbound failed for {year}"
    _, m_arr_kg, o_duty, o_perr, o_verr = out_res
    m_arr_t = m_arr_kg / 1000.0
    m_ret0_t = m_arr_t - mars_ops_t
    jd_arr = jd_dep + out_days
    jd_ret = jd_arr + stay_days

    ret_res = _solve_bcb_bvp(
        jd_ret, ret_days, m_ret0_t * 1000.0, ret_thrust_n, ret_isp_s, MARS_J2000, EARTH_J2000, _RET_GUESSES
    )
    assert ret_res is not None, f"Opposition return failed for {year}"
    _, m_end_kg, r_duty, r_perr, r_verr = ret_res
    m_end_t = m_end_kg / 1000.0
    reserve_t = m_end_t - m_dry_t

    rm_arr, _ = planet_state_j2000(jd_arr, MARS_J2000)
    r_arr_au = math.sqrt(rm_arr[0] ** 2 + rm_arr[1] ** 2 + rm_arr[2] ** 2) / AU_M
    return MarsWindowSolution(
        year=year,
        mission_class="opposition_40d",
        opposition_utc=jd_to_iso(jd_opp),
        dep_earth_utc=jd_to_iso(jd_dep),
        arr_mars_utc=jd_to_iso(jd_arr),
        dep_mars_utc=jd_to_iso(jd_ret),
        arr_earth_utc=jd_to_iso(jd_ret + ret_days),
        mars_r_arr_au=r_arr_au,
        out_days=out_days,
        stay_days=stay_days,
        ret_days=ret_days,
        total_days=out_days + stay_days + ret_days,
        out_duty=o_duty,
        ret_duty=r_duty,
        out_isp_s=4500.0,
        ret_isp_s=ret_isp_s,
        out_prop_t=m0_heeo_t - m_arr_t,
        mars_ops_prop_t=mars_ops_t,
        ret_prop_t=m_ret0_t - m_end_t,
        reserve_argon_t=reserve_t,
        out_pos_err_km=o_perr,
        out_vel_err_ms=o_verr,
        ret_pos_err_km=r_perr,
        ret_vel_err_ms=r_verr,
        closed=(reserve_t > 5.0),
    )


def run_mars_windows(verbose: bool = True) -> tuple[MarsWindowSolution, ...]:
    """Compute verified 3D JPL ephemeris Mars round trips across 2033, 2035, 2037, and 2039."""
    conj_specs = (
        (2033, 2035, 175),
        (2035, 2037, 175),
        (2037, 2039, 175),
        (2039, 2042, 205),
    )
    opp_specs = (
        (2033, 175, 260, 4500.0, 442.8),
        (2035, 175, 285, 5000.0, 406.0),
    )

    solutions = tuple(solve_conjunction_window(*spec) for spec in conj_specs) + tuple(
        solve_short_stay_opposition_window(*spec) for spec in opp_specs
    )

    if verbose:
        print("=== 3D JPL EPHEMERIS MARS ROUND-TRIP WINDOWS (2033-2039, 440.4 t HEEO) ===")
        for s in solutions:
            print(
                f"[{s.year} {s.mission_class:14s}] Dep {s.dep_earth_utc} -> Mars {s.arr_mars_utc} "
                f"(r={s.mars_r_arr_au:.3f}AU) -> Earth {s.arr_earth_utc} | "
                f"{s.out_days}d+{s.stay_days}d+{s.ret_days}d={s.total_days}d | "
                f"Ar={s.out_prop_t:.1f}+{s.mars_ops_prop_t:.1f}+{s.ret_prop_t:.1f}t "
                f"(res=+{s.reserve_argon_t:.1f}t) | DOP853 err=({s.out_pos_err_km:.1f}km / {s.ret_pos_err_km:.1f}km)"
            )
    return solutions


if __name__ == "__main__":
    sols = run_mars_windows(verbose=True)
    raise SystemExit(0 if all(s.closed for s in sols) else 1)
