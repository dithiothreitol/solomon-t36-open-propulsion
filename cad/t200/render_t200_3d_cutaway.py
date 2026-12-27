"""High-Resolution B-Rep 3D Cutaway Studio Renderer for SOLOMON-T200-EM (200 kWe).

Renders directly from the exact OpenCASCADE B-Rep solids built in solomon_t200_cadquery.py
using a vectorized NumPy Z-buffer Phong shader with glowing argon plasma core overlay.

Run via uv with CadQuery (Python 3.12):
    python -m uv run --python 3.12 --with cadquery --with pillow cad/t200/render_t200_3d_cutaway.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))

from solomon_t200_cadquery import build_solomon_t200_assembly  # noqa: E402

OUT_PATH = ROOT / "docs" / "assets" / "solomon_t200_em_3d_cutaway.png"


def _font(size: int, bold: bool = False, mono: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    paths = (
        [
            "C:/Windows/Fonts/consolab.ttf" if bold else "C:/Windows/Fonts/consola.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
            if bold
            else "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
        ]
        if mono
        else [
            "C:/Windows/Fonts/segoeuib.ttf" if bold else "C:/Windows/Fonts/segoeui.ttf",
            "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
            if bold
            else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        ]
    )
    for p in paths:
        if Path(p).exists():
            return ImageFont.truetype(p, size=size)
    return ImageFont.load_default()


def render_brep_cutaway() -> Path:
    """Tessellate exact B-Rep cutaway assembly and rasterize studio-lit 3D render."""
    _, cut_parts = build_solomon_t200_assembly(cutaway=True)

    w, h = 2000, 1200
    # Studio dark aerospace gradient background
    y_grad = np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None, None]
    bg_top = np.array([10.0, 17.0, 32.0], dtype=np.float32)
    bg_bot = np.array([22.0, 33.0, 56.0], dtype=np.float32)
    fb = np.broadcast_to(bg_top * (1.0 - y_grad) + bg_bot * y_grad, (h, w, 3)).copy()
    zbuf = np.full((h, w), 1.0e12, dtype=np.float32)

    # Isometric-perspective camera looking directly into the open +X, +Y cutaway quadrant!
    # Camera placed at (+X, +Y, +Z_off) looking toward center (0, 0, 620)
    cam_pos = np.array([1450.0, 1220.0, 1280.0], dtype=np.float64)
    target = np.array([0.0, 0.0, 610.0], dtype=np.float64)
    up_hint = np.array([0.0, 1.0, 0.0], dtype=np.float64)

    fwd = target - cam_pos
    fwd /= np.linalg.norm(fwd)
    right = np.cross(fwd, up_hint)
    right /= np.linalg.norm(right)
    up = np.cross(right, fwd)

    fov_scale = 1780.0
    cx_img = w * 0.50
    cy_img = h * 0.54

    # Two studio directional lights (warm key + cool rim) in world space
    l1 = np.array([0.60, 0.72, 0.35], dtype=np.float64)
    l1 /= np.linalg.norm(l1)
    l2 = np.array([-0.55, 0.25, 0.80], dtype=np.float64)
    l2 /= np.linalg.norm(l2)
    view_dir = -fwd
    h1 = l1 + view_dir
    h1 /= np.linalg.norm(h1)

    for _name, _group, wp, rgb in cut_parts:
        solid = wp.val()
        verts_raw, tris_raw = solid.tessellate(0.9)
        if not tris_raw:
            continue
        verts = np.array([[v.x, v.y, v.z] for v in verts_raw], dtype=np.float64)
        tris = np.array(tris_raw, dtype=np.int32)

        p0 = verts[tris[:, 0]]
        p1 = verts[tris[:, 1]]
        p2 = verts[tris[:, 2]]

        # Face normals
        e1 = p1 - p0
        e2 = p2 - p0
        nrm = np.cross(e1, e2)
        n_len = np.linalg.norm(nrm, axis=1, keepdims=True)
        valid = n_len[:, 0] > 1.0e-8
        p0, p1, p2, nrm = p0[valid], p1[valid], p2[valid], nrm[valid] / n_len[valid]

        # Project vertices to camera space
        def proj_pts(pts: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
            rel = pts - cam_pos[None, :]
            z_cam = rel @ fwd
            x_cam = rel @ right
            y_cam = rel @ up
            u = cx_img + fov_scale * (x_cam / z_cam)
            v = cy_img - fov_scale * (y_cam / z_cam)
            return u, v, z_cam

        u0, v0, z0 = proj_pts(p0)
        u1, v1, z1 = proj_pts(p1)
        u2, v2, z2 = proj_pts(p2)
        iz0, iz1, iz2 = 1.0 / z0, 1.0 / z1, 1.0 / z2

        # Two-sided shading so cutaway interiors stay richly lit
        ndv = np.sum(nrm * view_dir[None, :], axis=1)
        nrm = np.where(ndv[:, None] < 0.0, -nrm, nrm)
        d1 = np.clip(np.sum(nrm * l1[None, :], axis=1), 0.0, 1.0)
        d2 = np.clip(np.sum(nrm * l2[None, :], axis=1), 0.0, 1.0)
        spec = np.clip(np.sum(nrm * h1[None, :], axis=1), 0.0, 1.0) ** 28

        base_col = np.array(rgb, dtype=np.float64) * 255.0
        sh_col = (
            base_col[None, :] * (0.22 + 0.68 * d1[:, None] + 0.24 * d2[:, None])
            + np.array([255.0, 250.0, 240.0])[None, :] * (0.22 * spec[:, None])
        )
        sh_col = np.clip(sh_col, 0.0, 255.0).astype(np.float32)

        # Rasterize triangles via bounding-box barycentric test
        xmin = np.maximum(0, np.floor(np.minimum(np.minimum(u0, u1), u2)).astype(np.int32))
        xmax = np.minimum(w - 1, np.ceil(np.maximum(np.maximum(u0, u1), u2)).astype(np.int32))
        ymin = np.maximum(0, np.floor(np.minimum(np.minimum(v0, v1), v2)).astype(np.int32))
        ymax = np.minimum(h - 1, np.ceil(np.maximum(np.maximum(v0, v1), v2)).astype(np.int32))

        area = (u1 - u0) * (v2 - v0) - (u2 - u0) * (v1 - v0)
        keep = (np.abs(area) > 0.05) & (xmax >= xmin) & (ymax >= ymin) & (z0 > 50.0) & (z1 > 50.0) & (z2 > 50.0)
        idxs = np.nonzero(keep)[0]

        for ti in idxs:
            x0i, x1i = int(xmin[ti]), int(xmax[ti])
            y0i, y1i = int(ymin[ti]), int(ymax[ti])
            xs = np.arange(x0i, x1i + 1, dtype=np.float64)[None, :]
            ys = np.arange(y0i, y1i + 1, dtype=np.float64)[:, None]
            inv_a = 1.0 / area[ti]
            w0 = ((u1[ti] - xs) * (v2[ti] - ys) - (u2[ti] - xs) * (v1[ti] - ys)) * inv_a
            w1 = ((u2[ti] - xs) * (v0[ti] - ys) - (u0[ti] - xs) * (v2[ti] - ys)) * inv_a
            w2 = 1.0 - w0 - w1
            inside = (w0 >= -1e-4) & (w1 >= -1e-4) & (w2 >= -1e-4)
            if not np.any(inside):
                continue
            zz = (1.0 / (w0 * iz0[ti] + w1 * iz1[ti] + w2 * iz2[ti])).astype(np.float32)
            sub_z = zbuf[y0i : y1i + 1, x0i : x1i + 1]
            closer = inside & (zz < sub_z)
            if np.any(closer):
                sub_z[closer] = zz[closer]
                fb[y0i : y1i + 1, x0i : x1i + 1][closer] = sh_col[ti]

    # Add luminous argon plasma core & nozzle exhaust plume along centerline
    img = Image.fromarray(fb.astype(np.uint8), mode="RGB").convert("RGBA")
    plume = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    pd = ImageDraw.Draw(plume)

    def proj_single(z_mm: float, r_mm: float = 0.0) -> tuple[float, float, float]:
        rel = np.array([0.0, r_mm, z_mm], dtype=np.float64) - cam_pos
        zc = float(rel @ fwd)
        return (
            cx_img + fov_scale * float(rel @ right) / zc,
            cy_img - fov_scale * float(rel @ up) / zc,
            fov_scale / zc,
        )

    # Volumetric additive-like translucent argon plasma discs along the bore & exhaust plume
    for z_mm in np.linspace(95.0, 1780.0, 110):
        if z_mm < 420.0:
            r_p = 36.0
        elif z_mm < 665.0:
            r_p = 18.0
        elif z_mm < 1100.0:
            r_p = 26.0
        else:
            r_p = 26.0 + 0.24 * (z_mm - 1100.0)
        ux, uy, sc = proj_single(float(z_mm))
        rad_px = max(3, int(r_p * sc))
        alpha_outer = 32 if z_mm < 1340.0 else max(8, int(36 * (1.0 - (z_mm - 1340.0) / 500.0)))
        pd.ellipse(
            [ux - rad_px * 1.4, uy - rad_px * 1.4, ux + rad_px * 1.4, uy + rad_px * 1.4],
            fill=(56, 189, 248, alpha_outer),
        )
        pd.ellipse(
            [ux - rad_px * 0.65, uy - rad_px * 0.65, ux + rad_px * 0.65, uy + rad_px * 0.65],
            fill=(224, 242, 254, min(95, alpha_outer * 2)),
        )

    img = Image.alpha_composite(img, plume).convert("RGB")
    draw = ImageDraw.Draw(img)

    # Crisp aerospace header & engineering legend overlay
    f_title = _font(26, bold=True)
    f_sub = _font(15, bold=False)
    f_mono = _font(14, bold=True, mono=True)

    draw.rectangle([28, 22, w - 28, 98], fill=(15, 23, 42), outline=(56, 189, 248), width=2)
    draw.text(
        (48, 32),
        "SOLOMON-T200-EM (200 kWe): DIRECT B-REP 3D QUARTER-CUTAWAY RENDER",
        fill=(248, 250, 252),
        font=f_title,
    )
    draw.text(
        (48, 66),
        "Rendered directly from CadQuery OpenCASCADE B-Rep (cad/t200/exports/solomon_t200_em_cutaway.step)  |  OD 590 mm, L 1525 mm, 300.0 kg",
        fill=(186, 230, 253),
        font=f_sub,
    )

    # Bottom specs bar
    draw.rectangle([28, h - 88, w - 28, h - 24], fill=(15, 23, 42), outline=(51, 65, 85), width=2)
    draw.text(
        (48, h - 76),
        "HARDWARE FEATURES: 3x TRL 9 LPTC-NG Cryocoolers (45 K) | 4x 12 mm REBCO Coils on Flanged Ti-6Al-4V Bobbins | 8 mm M2-M3 Barrel (69.2 kN)\n"
        "12x M10 A286 Tie-Rods | 6x G10-FR4 V-Truss Struts (f_lat=73 Hz) | 24-Bar Mo/W Faraday + Isolated 2-Ph ICRH | 4-Pt Gimbal @ z_CoM=635 mm",
        fill=(226, 232, 240),
        font=f_mono,
    )

    img.save(OUT_PATH)
    print(f"Saved 3D B-Rep cutaway render: {OUT_PATH} ({OUT_PATH.stat().st_size / 1024:.1f} KB)")
    return OUT_PATH


if __name__ == "__main__":
    render_brep_cutaway()
