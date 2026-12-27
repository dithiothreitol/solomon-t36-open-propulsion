"""Generate Social Preview (1280x640 PNG) and 3D B-Rep Turntable Animation (MP4 + GIF).

Renders directly from the CadQuery OpenCASCADE B-Rep cutaway assembly in solomon_t200_cadquery.py.
Outputs:
  1. docs/assets/solomon_t200_social_preview.png (1280x640 GitHub Social Preview & Open Graph card)
  2. <out_dir>/solomon_t200_em_turntable.mp4      (1024x576 H.264 15 fps 8.0 s seamless 360-deg orbit)
  3. <out_dir>/solomon_t200_em_turntable.gif      (720x405 palette-optimized looping GIF)

Run via uv with CadQuery and Pillow (Python 3.12):
    python -m uv run --python 3.12 --with cadquery --with pillow cad/t200/generate_launch_media.py <out_dir>
"""

from __future__ import annotations

import math
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))

from solomon_t200_cadquery import build_solomon_t200_assembly  # noqa: E402

SOCIAL_REPO_PATH = ROOT / "docs" / "assets" / "solomon_t200_social_preview.png"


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


def _tessellate_parts(
    cut_parts: list[tuple[str, str, object, tuple[float, float, float]]],
    tolerance: float = 1.4,
) -> list[tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]]:
    """Pre-tessellate OpenCASCADE B-Rep solids once for fast multi-frame rendering."""
    meshes: list[tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]] = []
    for _name, _group, wp, rgb in cut_parts:
        solid = wp.val()
        verts_raw, tris_raw = solid.tessellate(tolerance)
        if not tris_raw:
            continue
        verts = np.array([[v.x, v.y, v.z] for v in verts_raw], dtype=np.float64)
        tris = np.array(tris_raw, dtype=np.int32)
        p0 = verts[tris[:, 0]]
        p1 = verts[tris[:, 1]]
        p2 = verts[tris[:, 2]]
        nrm = np.cross(p1 - p0, p2 - p0)
        n_len = np.linalg.norm(nrm, axis=1, keepdims=True)
        valid = n_len[:, 0] > 1.0e-8
        meshes.append(
            (
                p0[valid],
                p1[valid],
                p2[valid],
                nrm[valid] / n_len[valid],
                np.array(rgb, dtype=np.float64) * 255.0,
            )
        )
    return meshes


def _render_frame(
    meshes: list[tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]],
    w: int,
    h: int,
    cam_pos: np.ndarray,
    target: np.ndarray,
    fov_scale: float,
    cx_frac: float = 0.50,
    cy_frac: float = 0.52,
) -> Image.Image:
    """Render one studio-lit Phong B-Rep frame with glowing argon plasma core."""
    y_grad = np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None, None]
    bg_top = np.array([10.0, 17.0, 32.0], dtype=np.float32)
    bg_bot = np.array([22.0, 34.0, 58.0], dtype=np.float32)
    fb = np.broadcast_to(bg_top * (1.0 - y_grad) + bg_bot * y_grad, (h, w, 3)).copy()
    zbuf = np.full((h, w), 1.0e12, dtype=np.float32)

    up_hint = np.array([0.0, 1.0, 0.0], dtype=np.float64)
    fwd = target - cam_pos
    fwd /= np.linalg.norm(fwd)
    right = np.cross(fwd, up_hint)
    if np.linalg.norm(right) < 1.0e-6:
        right = np.array([1.0, 0.0, 0.0], dtype=np.float64)
    right /= np.linalg.norm(right)
    up = np.cross(right, fwd)

    cx_img = w * cx_frac
    cy_img = h * cy_frac

    # Camera-locked studio key + rim lighting so illumination stays crisp around 360 deg
    view_dir = -fwd
    l1 = 0.52 * view_dir + 0.62 * up + 0.58 * right
    l1 /= np.linalg.norm(l1)
    l2 = 0.35 * view_dir - 0.25 * up - 0.90 * right
    l2 /= np.linalg.norm(l2)
    h1 = l1 + view_dir
    h1 /= np.linalg.norm(h1)

    for p0, p1, p2, nrm_in, base_col in meshes:
        def proj(pts: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
            rel = pts - cam_pos[None, :]
            zc = rel @ fwd
            return (
                cx_img + fov_scale * ((rel @ right) / zc),
                cy_img - fov_scale * ((rel @ up) / zc),
                zc,
            )

        u0, v0, z0 = proj(p0)
        u1, v1, z1 = proj(p1)
        u2, v2, z2 = proj(p2)
        iz0, iz1, iz2 = 1.0 / z0, 1.0 / z1, 1.0 / z2

        ndv = np.sum(nrm_in * view_dir[None, :], axis=1)
        nrm = np.where(ndv[:, None] < 0.0, -nrm_in, nrm_in)
        d1 = np.clip(np.sum(nrm * l1[None, :], axis=1), 0.0, 1.0)
        d2 = np.clip(np.sum(nrm * l2[None, :], axis=1), 0.0, 1.0)
        spec = np.clip(np.sum(nrm * h1[None, :], axis=1), 0.0, 1.0) ** 26

        sh_col = (
            base_col[None, :] * (0.24 + 0.66 * d1[:, None] + 0.24 * d2[:, None])
            + np.array([255.0, 250.0, 240.0])[None, :] * (0.20 * spec[:, None])
        )
        sh_col = np.clip(sh_col, 0.0, 255.0).astype(np.float32)

        xmin = np.maximum(0, np.floor(np.minimum(np.minimum(u0, u1), u2)).astype(np.int32))
        xmax = np.minimum(w - 1, np.ceil(np.maximum(np.maximum(u0, u1), u2)).astype(np.int32))
        ymin = np.maximum(0, np.floor(np.minimum(np.minimum(v0, v1), v2)).astype(np.int32))
        ymax = np.minimum(h - 1, np.ceil(np.maximum(np.maximum(v0, v1), v2)).astype(np.int32))

        area = (u1 - u0) * (v2 - v0) - (u2 - u0) * (v1 - v0)
        keep = (
            (np.abs(area) > 0.08)
            & (xmax >= xmin)
            & (ymax >= ymin)
            & (z0 > 50.0)
            & (z1 > 50.0)
            & (z2 > 50.0)
        )
        for ti in np.nonzero(keep)[0]:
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

    # Z-buffer-occluded volumetric argon plasma core and open exhaust plume
    fb_out = fb.astype(np.float32)
    outer_col = np.array([56.0, 189.0, 248.0], dtype=np.float32)
    core_col = np.array([224.0, 242.0, 254.0], dtype=np.float32)

    for z_mm in np.linspace(110.0, 1740.0, 82):
        if z_mm < 420.0:
            r_p = 35.0
        elif z_mm < 665.0:
            r_p = 18.0
        elif z_mm < 1100.0:
            r_p = 26.0
        else:
            r_p = 26.0 + 0.24 * (z_mm - 1100.0)
        rel = np.array([0.0, 0.0, float(z_mm)], dtype=np.float64) - cam_pos
        zc = float(rel @ fwd)
        if zc < 50.0:
            continue
        ux = cx_img + fov_scale * float(rel @ right) / zc
        uy = cy_img - fov_scale * float(rel @ up) / zc
        rad_px = max(2.0, r_p * (fov_scale / zc))
        r_ext = math.ceil(rad_px * 1.45)
        x0i = max(0, int(ux) - r_ext)
        x1i = min(w - 1, int(ux) + r_ext)
        y0i = max(0, int(uy) - r_ext)
        y1i = min(h - 1, int(uy) + r_ext)
        if x1i < x0i or y1i < y0i:
            continue
        xs = np.arange(x0i, x1i + 1, dtype=np.float32)[None, :] - float(ux)
        ys = np.arange(y0i, y1i + 1, dtype=np.float32)[:, None] - float(uy)
        d2 = xs * xs + ys * ys
        vis = (zc - r_p) < zbuf[y0i : y1i + 1, x0i : x1i + 1]
        alpha_base = 0.11 if z_mm < 1340.0 else max(0.025, 0.13 * (1.0 - (z_mm - 1340.0) / 480.0))

        m_out = vis & (d2 <= (rad_px * 1.4) ** 2)
        if np.any(m_out):
            patch = fb_out[y0i : y1i + 1, x0i : x1i + 1]
            patch[m_out] = patch[m_out] * (1.0 - alpha_base) + outer_col * alpha_base
        m_core = vis & (d2 <= (rad_px * 0.62) ** 2)
        if np.any(m_core):
            a_c = min(0.32, alpha_base * 2.0)
            patch = fb_out[y0i : y1i + 1, x0i : x1i + 1]
            patch[m_core] = patch[m_core] * (1.0 - a_c) + core_col * a_c

    return Image.fromarray(np.clip(fb_out, 0.0, 255.0).astype(np.uint8), mode="RGB")


def generate_social_preview(
    meshes: list[tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]],
    artifact_dir: Path | None,
) -> Path:
    """Create 1280x640 GitHub Social Preview & Open Graph showcase card."""
    w, h = 1280, 640
    cam_pos = np.array([1500.0, 1180.0, 1340.0], dtype=np.float64)
    target = np.array([0.0, 0.0, 610.0], dtype=np.float64)
    img = _render_frame(meshes, w, h, cam_pos, target, fov_scale=1160.0, cx_frac=0.31, cy_frac=0.53)

    # Smooth translucent right-side dark panel for razor-sharp thumbnail typography
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    od.rounded_rectangle([725, 36, 1244, 604], radius=18, fill=(10, 18, 34, 224), outline=(56, 189, 248, 220), width=2)
    img = Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")
    draw = ImageDraw.Draw(img)

    # Outer cyan frame accent
    draw.rectangle([16, 16, w - 16, h - 16], outline=(51, 65, 85), width=2)

    f_kicker = _font(17, bold=True, mono=True)
    f_h1 = _font(44, bold=True)
    f_h2 = _font(22, bold=False)
    f_pill = _font(17, bold=True, mono=True)
    f_foot = _font(15, bold=False)

    draw.text((756, 62), "OPEN-SOURCE SPACE PROPULSION  |  v1.5", fill=(56, 189, 248), font=f_kicker)
    draw.text((756, 94), "SOLOMON", fill=(248, 250, 252), font=f_h1)
    draw.text((756, 146), "T200-EM & T36", fill=(125, 211, 252), font=f_h1)
    draw.text(
        (756, 208),
        "Electrodeless Argon RF Magnetoplasma\nThrusters (2026 Physics, Zero Sci-Fi)",
        fill=(203, 213, 225),
        font=f_h2,
    )

    pills = [
        ("3D B-Rep CAD + Live WebGL Viewer", (14, 165, 233)),
        ("200 kWe TRL 5-9 | NASA VF-5 Ready", (16, 185, 129)),
        ("VX-200 Blind V&V: 0.27 sigma", (245, 158, 11)),
        ("32/32 CI Gates | 3 kW Lab ($21.5k)", (168, 85, 247)),
    ]
    py = 290
    for text, accent in pills:
        draw.rounded_rectangle([756, py, 1214, py + 48], radius=10, fill=(22, 34, 56), outline=accent, width=2)
        draw.rectangle([766, py + 12, 774, py + 36], fill=accent)
        draw.text((788, py + 14), text, fill=(241, 245, 249), font=f_pill)
        py += 62

    draw.text(
        (756, 558),
        "MIT  |  CERN-OHL-P v2  |  CC-BY-SA-4.0",
        fill=(148, 163, 184),
        font=f_foot,
    )
    # Subtle caption on bottom-left under 3D cutaway
    draw.text(
        (36, 592),
        "SOLOMON-T200-EM  |  OD 590 mm  |  300 kg  |  45 K REBCO  |  600 V SEB-Safe SiC",
        fill=(186, 230, 253),
        font=_font(14, bold=True, mono=True),
    )

    img.save(SOCIAL_REPO_PATH, optimize=True)
    print(f"Saved Social Preview: {SOCIAL_REPO_PATH} ({SOCIAL_REPO_PATH.stat().st_size / 1024:.1f} KB)")
    if artifact_dir is not None:
        artifact_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy2(SOCIAL_REPO_PATH, artifact_dir / "solomon_t200_social_preview.png")
    return SOCIAL_REPO_PATH


def generate_turntable_media(
    meshes: list[tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]],
    out_dir: Path,
    n_frames: int = 96,
    fps: int = 16,
) -> tuple[Path, Path]:
    """Render seamless 360-deg 3D cutaway turntable animation to MP4 (H.264) and GIF."""
    out_dir.mkdir(parents=True, exist_ok=True)
    mp4_path = out_dir / "solomon_t200_em_turntable.mp4"
    gif_path = out_dir / "solomon_t200_em_turntable.gif"

    w, h = 1024, 576
    target = np.array([0.0, 0.0, 610.0], dtype=np.float64)
    radius = 1850.0
    f_title = _font(19, bold=True)
    f_sub = _font(13, bold=True, mono=True)

    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        for k in range(n_frames):
            # Start looking right into the open (+X, +Y) cutaway quadrant and orbit smoothly 360 deg
            ang = 0.72 + (2.0 * math.pi * k) / n_frames
            elev_y = 660.0 + 260.0 * math.sin(2.0 * math.pi * k / n_frames)
            cam_pos = np.array(
                [
                    radius * math.cos(ang),
                    elev_y,
                    610.0 + radius * math.sin(ang),
                ],
                dtype=np.float64,
            )
            frame = _render_frame(meshes, w, h, cam_pos, target, fov_scale=940.0, cx_frac=0.50, cy_frac=0.52)
            draw = ImageDraw.Draw(frame)
            draw.rectangle([16, 14, w - 16, 54], fill=(12, 20, 36), outline=(56, 189, 248), width=1)
            draw.text(
                (28, 22),
                "SOLOMON-T200-EM (200 kWe)  |  Open-Source 3D B-Rep CAD Cutaway",
                fill=(248, 250, 252),
                font=f_title,
            )
            draw.rectangle([16, h - 42, w - 16, h - 14], fill=(12, 20, 36), outline=(51, 65, 85), width=1)
            draw.text(
                (28, h - 35),
                "OD 590 mm | 300 kg | 45 K REBCO (3.06 T) | 24-Bar Mo/W Faraday | G10 Struts (f_lat=73 Hz) | NASA VF-5 Qualified",
                fill=(186, 230, 253),
                font=f_sub,
            )
            frame.save(tmp_path / f"frame_{k:04d}.png")

        ffmpeg = shutil.which("ffmpeg")
        if ffmpeg is None:
            raise RuntimeError("ffmpeg executable not found on PATH")

        # 1. Crisp 1024x576 H.264 MP4 for X, Reddit, LinkedIn (2 loops = 12 s total for better autoplay engagement)
        subprocess.run(
            [
                ffmpeg,
                "-y",
                "-stream_loop",
                "1",
                "-framerate",
                str(fps),
                "-i",
                str(tmp_path / "frame_%04d.png"),
                "-c:v",
                "libx264",
                "-pix_fmt",
                "yuv420p",
                "-crf",
                "19",
                "-movflags",
                "+faststart",
                str(mp4_path),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )

        # 2. High-quality 2-pass palette GIF (720x405, 1 loop = 6 s seamless)
        palette = tmp_path / "palette.png"
        vf_scale = "scale=720:405:flags=lanczos"
        subprocess.run(
            [
                ffmpeg,
                "-y",
                "-framerate",
                str(fps),
                "-i",
                str(tmp_path / "frame_%04d.png"),
                "-vf",
                f"{vf_scale},palettegen=max_colors=192:stats_mode=diff",
                str(palette),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        subprocess.run(
            [
                ffmpeg,
                "-y",
                "-framerate",
                str(fps),
                "-i",
                str(tmp_path / "frame_%04d.png"),
                "-i",
                str(palette),
                "-lavfi",
                f"{vf_scale} [x]; [x][1:v] paletteuse=dither=bayer:bayer_scale=3",
                str(gif_path),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )

    print(f"Saved Turntable MP4: {mp4_path} ({mp4_path.stat().st_size / 1024:.1f} KB)")
    print(f"Saved Turntable GIF: {gif_path} ({gif_path.stat().st_size / 1024:.1f} KB)")
    return mp4_path, gif_path


def main() -> None:
    out_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else (ROOT / "docs" / "assets")
    _, cut_parts = build_solomon_t200_assembly(cutaway=True)
    meshes = _tessellate_parts(cut_parts, tolerance=1.4)
    generate_social_preview(meshes, out_dir)
    generate_turntable_media(meshes, out_dir, n_frames=72, fps=15)


if __name__ == "__main__":
    main()
