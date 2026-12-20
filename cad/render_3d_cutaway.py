"""Analytical 3D CSG raytracer rendering the exact SOLOMON-T36 CAD quarter-cutaway and plasma plume.

Generates studio-lit 3D technical renders directly from the parametric CAD dimensions and
the exact Biot-Savart magnetic flux tube using cache-chunked NumPy evaluation.
"""

import math
import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "sim" / "python"))

from solomon_sim.constants import STAGE2_COILS  # noqa: E402
from solomon_sim.stage1_plasma import bz_total  # noqa: E402


@dataclass(frozen=True)
class Material:
    color: tuple[float, float, float]
    metallic: float = 0.0
    roughness: float = 0.35
    stripe_freq: float = 0.0
    stripe_axis: str = "z"


MATERIALS: dict[str, Material] = {
    "cfrp": Material((0.14, 0.16, 0.19), metallic=0.15, roughness=0.45),
    "ti": Material((0.52, 0.56, 0.62), metallic=0.80, roughness=0.28),
    "ti_dark": Material((0.34, 0.37, 0.42), metallic=0.75, roughness=0.35),
    "w25re": Material((0.24, 0.25, 0.28), metallic=0.85, roughness=0.32),
    "aln": Material((0.88, 0.89, 0.91), metallic=0.05, roughness=0.38),
    "si3n4": Material((0.36, 0.54, 0.68), metallic=0.15, roughness=0.36, stripe_freq=72.0, stripe_axis="theta"),
    "ag_cu": Material((0.88, 0.85, 0.80), metallic=0.92, roughness=0.18),
    "cu_rf": Material((0.90, 0.64, 0.38), metallic=0.90, roughness=0.20),
    "rebco": Material((0.84, 0.50, 0.20), metallic=0.88, roughness=0.24, stripe_freq=0.35, stripe_axis="z"),
    "mo_bar": Material((0.18, 0.21, 0.27), metallic=0.88, roughness=0.22),
    "mli_gold": Material((0.90, 0.72, 0.28), metallic=0.92, roughness=0.22),
    "steel": Material((0.70, 0.73, 0.78), metallic=0.88, roughness=0.22),
}


@dataclass(frozen=True)
class Primitive:
    kind: str  # 'tube', 'cone', 'slotted_tube', 'offaxis_cyl'
    z0: float
    z1: float
    r_in: float
    r_out: float
    mat: str
    cutaway: bool = True
    r_in1: float = 0.0
    r_out1: float = 0.0
    n_bars: int = 0
    bar_duty: float = 0.5
    cx: float = 0.0
    cy: float = 0.0


def build_scene_primitives() -> list[Primitive]:
    """Exact SOLOMON-T36 CAD primitives (dimensions in mm)."""
    return [
        # Upstream propellant inlet and W-25Re back-plate
        Primitive("tube", -140.0, 110.0, 14.0, 20.0, "steel", cutaway=False),
        Primitive("tube", 110.0, 146.0, 0.0, 155.0, "ti_dark"),
        Primitive("tube", 146.0, 150.0, 0.0, 150.0, "w25re"),
        # Sintered AlN ceramic liner (5 mm wall)
        Primitive("tube", 150.0, 735.0, 150.0, 155.0, "aln"),
        Primitive("cone", 735.0, 775.0, 150.0, 155.0, "aln", r_in1=80.0, r_out1=85.0),
        Primitive("tube", 775.0, 1135.0, 80.0, 85.0, "aln"),
        Primitive("cone", 1135.0, 1175.0, 80.0, 85.0, "aln", r_in1=115.0, r_out1=120.0),
        Primitive("tube", 1175.0, 1900.0, 115.0, 120.0, "aln"),
        # Bonded Si3N4 2.5 MPa He micro-channel jacket (+6 mm radial)
        Primitive("tube", 150.0, 735.0, 155.0, 161.0, "si3n4"),
        Primitive("cone", 735.0, 775.0, 155.0, 161.0, "si3n4", r_in1=85.0, r_out1=91.0),
        Primitive("tube", 775.0, 1135.0, 85.0, 91.0, "si3n4"),
        Primitive("cone", 1135.0, 1175.0, 85.0, 91.0, "si3n4", r_in1=120.0, r_out1=126.0),
        Primitive("tube", 1175.0, 1900.0, 120.0, 126.0, "si3n4"),
        # Helicon Nagoya-III double-saddle antenna (2 end rings + 2 axial straps)
        Primitive("tube", 280.0, 300.0, 162.0, 174.0, "ag_cu"),
        Primitive("tube", 400.0, 420.0, 162.0, 174.0, "ag_cu"),
        Primitive("slotted_tube", 300.0, 400.0, 162.0, 174.0, "ag_cu", n_bars=2, bar_duty=0.11),
        # 24-bar slotted Mo/W Faraday shield (z=1200..1800 mm, r=126..128.5 mm)
        Primitive("slotted_tube", 1200.0, 1800.0, 126.0, 128.5, "mo_bar", n_bars=24, bar_duty=0.45),
        # Rotating 2-phase ICRH saddle antennas (end rings + 4 axial straps)
        Primitive("tube", 1220.0, 1244.0, 129.0, 143.0, "cu_rf"),
        Primitive("tube", 1756.0, 1780.0, 129.0, 143.0, "cu_rf"),
        Primitive("slotted_tube", 1244.0, 1756.0, 129.0, 143.0, "cu_rf", n_bars=4, bar_duty=0.14),
        # Four 40 K HTS REBCO 600 A coils (C1..C4)
        Primitive("tube", 70.0, 630.0, 220.0, 240.0, "rebco"),
        Primitive("tube", 790.0, 1110.0, 180.0, 235.0, "rebco"),
        Primitive("tube", 1240.0, 1800.0, 230.0, 260.0, "rebco"),
        Primitive("tube", 2000.0, 2240.0, 340.0, 365.0, "rebco"),
        # Inter-coil Ti-6Al-4V 40 K compression barrel (C2 to C3) and structural spacers
        Primitive("tube", 1110.0, 1240.0, 228.0, 234.0, "ti"),
        Primitive("tube", 630.0, 790.0, 226.0, 232.0, "ti_dark"),
        Primitive("tube", 1800.0, 2000.0, 250.0, 256.0, "ti_dark"),
        # Stepped 380 K cryostat inner warm bore + 0.5 mm Ag/Cu ICRH eddy shield
        Primitive("tube", 40.0, 720.0, 195.0, 200.0, "ti"),
        Primitive("cone", 720.0, 750.0, 195.0, 200.0, "ti", r_in1=145.0, r_out1=150.0),
        Primitive("tube", 750.0, 1155.0, 145.0, 150.0, "ti"),
        Primitive("cone", 1155.0, 1185.0, 145.0, 150.0, "ti", r_in1=215.0, r_out1=220.0),
        Primitive("tube", 1185.0, 1915.0, 215.0, 220.0, "ti"),
        Primitive("tube", 1185.0, 1915.0, 213.5, 215.0, "ag_cu"),
        Primitive("cone", 1915.0, 1975.0, 215.0, 220.0, "ti", r_in1=305.0, r_out1=310.0),
        Primitive("tube", 1975.0, 2320.0, 305.0, 310.0, "ti"),
        # 120 K gold MLI radiation shield
        Primitive("tube", 65.0, 2295.0, 395.0, 398.5, "mli_gold"),
        # Outer CFRP / Ti-6Al-4V cryostat shell (OD 920 mm) and bolted end flanges
        Primitive("tube", 60.0, 2300.0, 452.0, 460.0, "cfrp"),
        Primitive("tube", 40.0, 60.0, 195.0, 464.0, "ti"),
        Primitive("tube", 2300.0, 2320.0, 305.0, 464.0, "ti"),
        # Twin external pulse-tube cryocoolers on rear flange
        Primitive("offaxis_cyl", -220.0, 40.0, 0.0, 64.0, "steel", cutaway=False, cx=240.0, cy=180.0),
        Primitive("offaxis_cyl", -220.0, 40.0, 0.0, 64.0, "steel", cutaway=False, cx=-220.0, cy=-195.0),
    ]


def _normalize(v: np.ndarray) -> np.ndarray:
    norm = np.linalg.norm(v, axis=-1, keepdims=True)
    return v / np.maximum(norm, 1.0e-12)


def _in_slotted_bars(x: np.ndarray, y: np.ndarray, n_bars: int, duty: float) -> np.ndarray:
    period = (2.0 * math.pi) / n_bars
    ang = (np.arctan2(y, x) + 0.5 * period) % period
    return np.abs(ang - 0.5 * period) <= (0.5 * duty * period)


def trace_chunk(
    orig: np.ndarray,
    dirs: np.ndarray,
    prims: list[Primitive],
    t_max: float = 1.0e7,
    shadow_only: bool = False,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Exact vectorized CSG ray intersection for one cache-friendly ray chunk."""
    n_rays = dirs.shape[0]
    best_t = np.full(n_rays, t_max, dtype=np.float32)
    best_n = np.zeros((n_rays, 3), dtype=np.float32)
    best_mat = np.full(n_rays, -1, dtype=np.int16)
    mat_to_idx = {k: i for i, k in enumerate(MATERIALS.keys())}

    ox, oy, oz = orig[:, 0], orig[:, 1], orig[:, 2]
    dx, dy, dz = dirs[:, 0], dirs[:, 1], dirs[:, 2]
    a_xy = dx * dx + dy * dy
    a_xy_safe = np.where(a_xy > 1.0e-10, a_xy, 1.0)
    dz_safe = np.where(np.abs(dz) > 1.0e-10, dz, 1.0)
    dx_safe = np.where(np.abs(dx) > 1.0e-10, dx, 1.0)
    dy_safe = np.where(np.abs(dy) > 1.0e-10, dy, 1.0)
    t_min = 0.5

    def update(t_cand: np.ndarray, mask: np.ndarray, nx, ny, nz, m_id: int) -> None:
        hit = mask & (t_cand > t_min) & (t_cand < best_t)
        if not np.any(hit):
            return
        best_t[hit] = t_cand[hit]
        if not shadow_only:
            best_n[hit, 0] = nx[hit] if isinstance(nx, np.ndarray) else nx
            best_n[hit, 1] = ny[hit] if isinstance(ny, np.ndarray) else ny
            best_n[hit, 2] = nz[hit] if isinstance(nz, np.ndarray) else nz
            best_mat[hit] = m_id

    for p in prims:
        m_id = mat_to_idx[p.mat]
        if p.kind in ("tube", "slotted_tube", "offaxis_cyl"):
            pox = ox - p.cx if p.kind == "offaxis_cyl" else ox
            poy = oy - p.cy if p.kind == "offaxis_cyl" else oy
            b_xy = pox * dx + poy * dy
            c_base = pox * pox + poy * poy

            def valid_xy(x: np.ndarray, y: np.ndarray, prim: Primitive = p) -> np.ndarray:
                v = np.ones_like(x, dtype=bool)
                if prim.cutaway:
                    v &= ~((x < 0.0) & (y > 0.0))
                if prim.kind == "slotted_tube":
                    v &= _in_slotted_bars(x, y, prim.n_bars, prim.bar_duty)
                return v

            radii = [(p.r_out, 1.0)]
            if p.r_in > 0.0:
                radii.append((p.r_in, -1.0))
            for rad, n_sign in radii:
                disc = b_xy * b_xy - a_xy * (c_base - rad * rad)
                ok = (a_xy > 1.0e-10) & (disc >= 0.0)
                sq = np.sqrt(np.where(ok, disc, 0.0))
                for sgn in (-1.0, 1.0):
                    tc = (-b_xy + sgn * sq) / a_xy_safe
                    z_h = oz + tc * dz
                    x_h = pox + tc * dx
                    y_h = poy + tc * dy
                    m = ok & (z_h >= p.z0) & (z_h <= p.z1) & valid_xy(x_h, y_h)
                    update(tc, m, n_sign * x_h / rad, n_sign * y_h / rad, 0.0, m_id)

            for zc, nz_val in ((p.z0, -1.0), (p.z1, 1.0)):
                tc = (zc - oz) / dz_safe
                x_h = pox + tc * dx
                y_h = poy + tc * dy
                r2 = x_h * x_h + y_h * y_h
                m = (np.abs(dz) > 1.0e-10) & (r2 >= p.r_in**2) & (r2 <= p.r_out**2) & valid_xy(x_h, y_h)
                update(tc, m, 0.0, 0.0, nz_val, m_id)

            if p.cutaway:
                tc_x = -ox / dx_safe
                y_h = oy + tc_x * dy
                z_h = oz + tc_x * dz
                m_x = (
                    (np.abs(dx) > 1.0e-10)
                    & (y_h >= p.r_in)
                    & (y_h <= p.r_out)
                    & (z_h >= p.z0)
                    & (z_h <= p.z1)
                )
                if p.kind == "slotted_tube":
                    m_x &= _in_slotted_bars(np.zeros_like(y_h), y_h, p.n_bars, p.bar_duty)
                update(tc_x, m_x, -1.0, 0.0, 0.0, m_id)

                tc_y = -oy / dy_safe
                x_h = ox + tc_y * dx
                z_h = oz + tc_y * dz
                m_y = (
                    (np.abs(dy) > 1.0e-10)
                    & (x_h <= -p.r_in)
                    & (x_h >= -p.r_out)
                    & (z_h >= p.z0)
                    & (z_h <= p.z1)
                )
                if p.kind == "slotted_tube":
                    m_y &= _in_slotted_bars(x_h, np.zeros_like(x_h), p.n_bars, p.bar_duty)
                update(tc_y, m_y, 0.0, 1.0, 0.0, m_id)

        elif p.kind == "cone":
            dz_len = p.z1 - p.z0
            s_out = (p.r_out1 - p.r_out) / dz_len
            s_in = (p.r_in1 - p.r_in) / dz_len
            for r0, slope, n_sign in ((p.r_out, s_out, 1.0), (p.r_in, s_in, -1.0)):
                r_oz = r0 + slope * (oz - p.z0)
                k = slope * dz
                qa = a_xy - k * k
                qb = (ox * dx + oy * dy) - r_oz * k
                qc = (ox * ox + oy * oy) - r_oz * r_oz
                qa_safe = np.where(np.abs(qa) > 1.0e-10, qa, 1.0)
                disc = qb * qb - qa * qc
                ok = (np.abs(qa) > 1.0e-10) & (disc >= 0.0)
                sq = np.sqrt(np.where(ok, disc, 0.0))
                inv_len = 1.0 / math.sqrt(1.0 + slope * slope)
                for sgn in (-1.0, 1.0):
                    tc = (-qb + sgn * sq) / qa_safe
                    z_h = oz + tc * dz
                    x_h = ox + tc * dx
                    y_h = oy + tc * dy
                    r_h = np.maximum(np.sqrt(x_h * x_h + y_h * y_h), 1.0e-5)
                    m = ok & (z_h >= p.z0) & (z_h <= p.z1)
                    if p.cutaway:
                        m &= ~((x_h < 0.0) & (y_h > 0.0))
                    update(
                        tc,
                        m,
                        n_sign * (x_h / r_h) * inv_len,
                        n_sign * (y_h / r_h) * inv_len,
                        -n_sign * slope * inv_len,
                        m_id,
                    )

            if p.cutaway:
                tc_x = -ox / dx_safe
                y_h = oy + tc_x * dy
                z_h = oz + tc_x * dz
                ri_z = p.r_in + s_in * (z_h - p.z0)
                ro_z = p.r_out + s_out * (z_h - p.z0)
                m_x = (np.abs(dx) > 1.0e-10) & (z_h >= p.z0) & (z_h <= p.z1) & (y_h >= ri_z) & (y_h <= ro_z)
                update(tc_x, m_x, -1.0, 0.0, 0.0, m_id)

                tc_y = -oy / dy_safe
                x_h = ox + tc_y * dx
                z_h = oz + tc_y * dz
                ri_z = p.r_in + s_in * (z_h - p.z0)
                ro_z = p.r_out + s_out * (z_h - p.z0)
                m_y = (np.abs(dy) > 1.0e-10) & (z_h >= p.z0) & (z_h <= p.z1) & (x_h <= -ri_z) & (x_h >= -ro_z)
                update(tc_y, m_y, 0.0, 1.0, 0.0, m_id)

    return best_t, best_n, best_mat


def _plasma_glow_chunk(
    orig: np.ndarray,
    dirs: np.ndarray,
    t_hit: np.ndarray,
    z_lut_m: np.ndarray,
    rp_lut_mm: np.ndarray,
) -> np.ndarray:
    """Volumetric ray-marched argon plasma emission following the exact Biot-Savart flux tube."""
    ox, oy, oz = orig[:, 0], orig[:, 1], orig[:, 2]
    dx, dy, dz = dirs[:, 0], dirs[:, 1], dirs[:, 2]
    a = dx * dx + dy * dy
    b = ox * dx + oy * dy
    c = ox * ox + oy * oy - 420.0**2
    disc = b * b - a * c
    ok = (a > 1.0e-10) & (disc > 0.0)
    sq = np.sqrt(np.where(ok, disc, 0.0))
    a_safe = np.where(ok, a, 1.0)
    t0 = np.maximum((-b - sq) / a_safe, 0.0)
    t1 = np.minimum((-b + sq) / a_safe, t_hit)
    active = ok & (t1 > t0)

    glow = np.zeros((dirs.shape[0], 3), dtype=np.float32)
    idx = np.nonzero(active)[0]
    if idx.size == 0:
        return glow

    n_steps = 36
    t_a = t0[idx]
    dt = (t1[idx] - t_a) / n_steps
    acc_r = np.zeros_like(t_a)
    acc_g = np.zeros_like(t_a)
    acc_b = np.zeros_like(t_a)

    for s in range(n_steps):
        ts = t_a + (s + 0.5) * dt
        px = ox[idx] + ts * dx[idx]
        py = oy[idx] + ts * dy[idx]
        pz = oz[idx] + ts * dz[idx]
        in_z = (pz >= 155.0) & (pz <= 3150.0)
        if not np.any(in_z):
            continue
        r_p = np.sqrt(px * px + py * py)
        rp_env = np.interp(pz * 0.001, z_lut_m, rp_lut_mm)
        rad_prof = np.exp(-2.4 * (r_p / np.maximum(rp_env, 1.0)) ** 2)
        ax_int = (
            0.42
            + 0.95 * np.exp(-((pz - 950.0) / 220.0) ** 2)
            + 1.65 * np.exp(-((pz - 1540.0) / 420.0) ** 2)
            + 0.85 * np.exp(-((pz - 2200.0) / 480.0) ** 2)
        ) * np.exp(-np.maximum(pz - 2100.0, 0.0) / 680.0)
        ax_int = np.where(in_z, ax_int, 0.0)
        dens = rad_prof * ax_int * dt * 0.0052
        core = rad_prof * rad_prof
        acc_r += dens * (0.28 + 0.56 * core)
        acc_g += dens * (0.50 + 0.44 * core)
        acc_b += dens * (1.15 + 0.15 * core)

    glow[idx, 0] = acc_r
    glow[idx, 1] = acc_g
    glow[idx, 2] = acc_b
    return glow


def render_view(
    prims: list[Primitive],
    cam_pos: np.ndarray,
    look_at: np.ndarray,
    width: int,
    height: int,
    fov_deg: float = 29.0,
) -> np.ndarray:
    """Render an RGB float image [0, 1] using cache-chunked analytic CSG raytracing."""
    forward = _normalize(look_at - cam_pos)
    world_up = np.array([0.0, 1.0, 0.0], dtype=np.float64)
    right = _normalize(np.cross(forward, world_up))
    up = _normalize(np.cross(right, forward))

    aspect = width / height
    scale = math.tan(math.radians(0.5 * fov_deg))
    xs = (np.linspace(0.5, width - 0.5, width) / width * 2.0 - 1.0) * aspect * scale
    ys = (1.0 - np.linspace(0.5, height - 0.5, height) / height * 2.0) * scale
    gx, gy = np.meshgrid(xs, ys)

    all_dirs = (
        forward[None, None, :]
        + gx[:, :, None] * right[None, None, :]
        + gy[:, :, None] * up[None, None, :]
    )
    all_dirs = _normalize(all_dirs.reshape(-1, 3)).astype(np.float32)

    u_bg = np.linspace(-1.0, 1.0, width, dtype=np.float32)
    v_bg = np.linspace(-1.0, 1.0, height, dtype=np.float32)
    bgx, bgy = np.meshgrid(u_bg, v_bg)
    rad_bg = np.clip(1.0 - 0.58 * (bgx * bgx + bgy * bgy), 0.0, 1.0)
    rgb = np.stack(
        [0.006 + 0.012 * rad_bg, 0.009 + 0.016 * rad_bg, 0.015 + 0.026 * rad_bg],
        axis=-1,
    ).reshape(-1, 3)

    # Precompute Biot-Savart plasma flux tube lookup once
    z_lut_m = np.linspace(0.15, 3.20, 611)
    bz_lut = np.maximum(bz_total(z_lut_m, STAGE2_COILS), 0.025)
    b_hel = float(bz_total(0.35, STAGE2_COILS))
    phi = math.pi * (0.110**2) * b_hel
    rp_lut_mm = np.sqrt(phi / (math.pi * bz_lut)) * 1000.0

    mat_list = list(MATERIALS.values())
    mat_colors = np.array([m.color for m in mat_list], dtype=np.float32)
    mat_metal = np.array([m.metallic for m in mat_list], dtype=np.float32)
    mat_rough = np.array([m.roughness for m in mat_list], dtype=np.float32)

    l_key = _normalize(np.array([-0.62, 0.72, 0.32], dtype=np.float32))
    l_fill = _normalize(np.array([0.55, 0.35, -0.75], dtype=np.float32))
    l_rim = _normalize(np.array([0.25, -0.60, -0.76], dtype=np.float32))
    c_key = np.array([1.08, 1.04, 0.98], dtype=np.float32)
    c_fill = np.array([0.34, 0.44, 0.60], dtype=np.float32)
    c_rim = np.array([0.24, 0.34, 0.52], dtype=np.float32)
    c_amb = np.array([0.11, 0.13, 0.17], dtype=np.float32)

    cam_f32 = cam_pos.astype(np.float32)
    chunk_size = 65536
    n_total = all_dirs.shape[0]

    for start in range(0, n_total, chunk_size):
        end = min(start + chunk_size, n_total)
        dirs = all_dirs[start:end]
        orig = np.broadcast_to(cam_f32[None, :], dirs.shape)
        t_hit, normals, mat_ids = trace_chunk(orig, dirs, prims, t_max=1.0e7, shadow_only=False)

        hit_mask = mat_ids >= 0
        if np.any(hit_mask):
            h_idx = np.nonzero(hit_mask)[0]
            p_hit = orig[h_idx] + t_hit[h_idx, None] * dirs[h_idx]
            n_hit = normals[h_idx]
            v_dir = -dirs[h_idx]
            dot_nv = np.sum(n_hit * v_dir, axis=-1)
            n_hit = np.where(dot_nv[:, None] < 0.0, -n_hit, n_hit)

            # Shadow rays toward key light
            s_orig = p_hit + n_hit * 1.5
            s_dirs = np.broadcast_to(l_key[None, :], s_orig.shape)
            s_t, _, _ = trace_chunk(s_orig, s_dirs, prims, t_max=3000.0, shadow_only=True)
            shadow_fac = np.where(s_t < 2999.0, 0.30, 1.0).astype(np.float32)

            m_ids = mat_ids[h_idx]
            base_col = mat_colors[m_ids].copy()
            metallic = mat_metal[m_ids]
            roughness = mat_rough[m_ids]

            phi_ang = np.arctan2(p_hit[:, 1], p_hit[:, 0])
            for i, m in enumerate(mat_list):
                if m.stripe_freq <= 0.0:
                    continue
                sel = m_ids == i
                if not np.any(sel):
                    continue
                if m.stripe_axis == "z":
                    mod = 0.90 + 0.10 * np.sin(p_hit[sel, 2] * m.stripe_freq * 2.0 * math.pi)
                else:
                    mod = 0.88 + 0.12 * np.sin(phi_ang[sel] * m.stripe_freq)
                base_col[sel] *= mod[:, None]

            r_radial = np.sqrt(p_hit[:, 0] ** 2 + p_hit[:, 1] ** 2)
            ao = np.clip(0.56 + 0.44 * (r_radial / 460.0), 0.54, 1.0)

            ndotl_key = np.maximum(np.sum(n_hit * l_key[None, :], axis=-1), 0.0)
            ndotl_fill = np.maximum(np.sum(n_hit * l_fill[None, :], axis=-1), 0.0)
            ndotl_rim = np.maximum(np.sum(n_hit * l_rim[None, :], axis=-1), 0.0)

            h_key = _normalize(l_key[None, :] + v_dir)
            h_fill = _normalize(l_fill[None, :] + v_dir)
            shininess = np.clip((1.0 - roughness) ** 2 * 140.0 + 8.0, 8.0, 160.0)
            spec_key = np.maximum(np.sum(n_hit * h_key, axis=-1), 0.0) ** shininess
            spec_fill = np.maximum(np.sum(n_hit * h_fill, axis=-1), 0.0) ** (shininess * 0.5)
            fresnel = (1.0 - np.clip(np.sum(n_hit * v_dir, axis=-1), 0.0, 1.0)) ** 3.0
            spec_col = (1.0 - metallic[:, None]) * 0.35 + metallic[:, None] * base_col

            diff_term = (
                c_amb[None, :] * ao[:, None]
                + c_key[None, :] * (ndotl_key * shadow_fac)[:, None] * 0.92
                + c_fill[None, :] * ndotl_fill[:, None] * 0.54
                + c_rim[None, :] * ndotl_rim[:, None] * 0.36
            )
            spec_term = spec_col * (
                c_key[None, :] * (spec_key * shadow_fac)[:, None] * 0.95
                + c_fill[None, :] * spec_fill[:, None] * 0.32
                + c_rim[None, :] * fresnel[:, None] * 0.26
            )
            in_core = np.exp(-((r_radial - 115.0) / 95.0) ** 2) * (
                (p_hit[:, 2] >= 150.0) & (p_hit[:, 2] <= 2350.0)
            )
            plasma_bounce = np.array([0.10, 0.18, 0.34], dtype=np.float32)[None, :] * in_core[:, None] * 0.45
            rgb[start:end][h_idx] = (
                base_col * (1.0 - 0.55 * metallic[:, None]) * diff_term + spec_term + plasma_bounce
            )

        rgb[start:end] += _plasma_glow_chunk(orig, dirs, t_hit, z_lut_m, rp_lut_mm)

    # ACES-like filmic tone mapping + sRGB gamma
    rgb = (rgb * (2.51 * rgb + 0.03)) / (rgb * (2.43 * rgb + 0.59) + 0.14)
    rgb = np.clip(rgb, 0.0, 1.0) ** (1.0 / 2.2)
    return rgb.reshape(height, width, 3)


def _save_image_with_legend(rgb: np.ndarray, out_path: Path) -> None:
    """Save 3D cutaway render with crisp technical title bar and material key."""
    img = Image.fromarray((np.clip(rgb, 0.0, 1.0) * 255.0).astype(np.uint8), mode="RGB")
    draw = ImageDraw.Draw(img)
    w, h = img.size

    try:
        f_title = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 28)
        f_sub = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 17)
        f_leg = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 15)
    except OSError:
        f_title = ImageFont.load_default()
        f_sub = f_title
        f_leg = f_title

    draw.text((34, 24), "SOLOMON-T36 PARAMETRIC 3D CAD QUARTER-CUTAWAY", fill=(235, 240, 248), font=f_title)
    draw.text(
        (34, 60),
        "Analytical CSG studio render from verified CAD geometry (2800 mm x 920 mm OD) and Biot-Savart argon flux tube",
        fill=(155, 168, 186),
        font=f_sub,
    )

    legend = [
        ((38, 43, 52), "Ti/CFRP Cryostat (920 mm)"),
        ((230, 184, 72), "120 K MLI Shield"),
        ((214, 128, 51), "40 K HTS REBCO (C1-C4)"),
        ((224, 227, 232), "AlN Liner (5 mm)"),
        ((92, 138, 173), "Si3N4 2.5 MPa He Shroud"),
        ((230, 163, 97), "Ag-Cu Helicon & ICRH"),
        ((108, 160, 255), "Argon Plasma Core"),
    ]
    x_cur = 34
    y_bar = h - 42
    for col, label in legend:
        draw.rectangle([x_cur, y_bar, x_cur + 16, y_bar + 16], fill=col, outline=(95, 105, 122))
        draw.text((x_cur + 24, y_bar - 2), label, fill=(205, 215, 230), font=f_leg)
        x_cur += 262

    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path)
    print(f"Rendered: {out_path} ({w}x{h})")


def main() -> None:
    prims = build_scene_primitives()
    # Left = upstream inlet/cryocoolers, Right = open magnetic nozzle & expanding argon plume
    cam_pos = np.array([-3250.0, 1520.0, 1880.0], dtype=np.float64)
    look_at = np.array([0.0, -25.0, 1260.0], dtype=np.float64)
    rgb = render_view(prims, cam_pos, look_at, width=1920, height=1080, fov_deg=29.0)
    out_file = REPO_ROOT / "docs" / "assets" / "solomon_t36_3d_cutaway.png"
    _save_image_with_legend(rgb, out_file)


if __name__ == "__main__":
    main()
