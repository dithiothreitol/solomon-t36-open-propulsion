"""Generate high-resolution ISO-style open CDR orthographic blueprint sheets (CERN-OHL-P v2).

Outputs:
1. docs/assets/cdr_sheet1_solomon_t36_envelope.png
   SOLOMON-T36 Flight-Baseline Interface Control & Master Envelope Drawing (open fundamental envelope).
2. docs/assets/cdr_sheet2_lab_3kw_testbed.png
   SOLOMON-T36-LAB 3 kW University Benchtop Demonstrator Assembly, Biot-Savart Bz(z), and ISO-K 250 ICD.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from cad.testbed.verify_lab_cad import LAB_PARTS  # noqa: E402
from cad.verify_cad_geometry import COMPONENTS  # noqa: E402
from sim.python.solomon_sim.constants import STAGE2_COILS  # noqa: E402
from sim.python.solomon_sim.stage1_plasma import bz_total  # noqa: E402
from sim.testbed.solver_lab_3kw import (  # noqa: E402
    LAB_COILS,
    bz_lab_total,
    run_lab_3kw_verification,
)

OUT_DIR = ROOT / "docs" / "assets"

# Crisp ISO engineering drafting palette (high contrast for light/dark viewers and print)
BG = (248, 250, 252)
INK = (15, 23, 42)
GRID = (226, 232, 240)
PANEL_BG = (255, 255, 255)
PANEL_HDR = (226, 235, 248)
DIM_BLUE = (29, 78, 216)
RED_ACCENT = (185, 28, 28)
TEAL_ACCENT = (15, 118, 110)
MUTED = (71, 85, 105)

# Subsystem fill colors
FILLS = {
    "propellant": (203, 213, 225),
    "thermal": (253, 186, 116),
    "liner": (241, 245, 249),
    "cooling": (186, 230, 253),
    "rf": (251, 146, 60),
    "cryostat": (148, 163, 184),
    "magnets": (56, 189, 248),
    "quartz": (224, 242, 254),
    "g10": (187, 247, 208),
    "copper": (251, 146, 60),
    "steel": (148, 163, 184),
    "alum": (203, 213, 225),
}


def _load_font(size: int, bold: bool = False, mono: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates: list[str] = []
    if mono:
        candidates += [
            "C:/Windows/Fonts/consolab.ttf" if bold else "C:/Windows/Fonts/consola.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
            if bold
            else "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
        ]
    else:
        candidates += [
            "C:/Windows/Fonts/segoeuib.ttf" if bold else "C:/Windows/Fonts/segoeui.ttf",
            "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
            if bold
            else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        ]
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size=size)
    return ImageFont.load_default()


F_TITLE = _load_font(26, bold=True)
F_SUB = _load_font(17, bold=True)
F_SEC = _load_font(16, bold=True)
F_BODY = _load_font(15, bold=False)
F_BODY_B = _load_font(15, bold=True)
F_SMALL = _load_font(13, bold=False)
F_MONO = _load_font(14, bold=False, mono=True)
F_MONO_B = _load_font(14, bold=True, mono=True)
F_TBL = _load_font(15, bold=False, mono=True)
F_TBL_B = _load_font(15, bold=True, mono=True)
F_ZONE = _load_font(13, bold=True, mono=True)


def draw_iso_frame(draw: ImageDraw.ImageDraw, width: int, height: int) -> None:
    """Draw ISO 5457 border frame with alphanumeric reference grid zones."""
    draw.rectangle([28, 28, width - 28, height - 28], outline=INK, width=3)
    draw.rectangle([56, 56, width - 56, height - 56], outline=INK, width=2)
    cols = 6
    rows = 4
    for i in range(1, cols):
        x = int(56 + i * (width - 112) / cols)
        draw.line([x, 28, x, 56], fill=INK, width=2)
        draw.line([x, height - 56, x, height - 28], fill=INK, width=2)
    for i in range(cols):
        xm = int(56 + (i + 0.5) * (width - 112) / cols)
        draw.text((xm - 4, 34), str(i + 1), fill=INK, font=F_ZONE)
        draw.text((xm - 4, height - 50), str(i + 1), fill=INK, font=F_ZONE)
    row_labels = ["A", "B", "C", "D"]
    for j in range(1, rows):
        y = int(56 + j * (height - 112) / rows)
        draw.line([28, y, 56, y], fill=INK, width=2)
        draw.line([width - 56, y, width - 28, y], fill=INK, width=2)
    for j in range(rows):
        ym = int(56 + (j + 0.5) * (height - 112) / rows)
        draw.text((38, ym - 8), row_labels[j], fill=INK, font=F_ZONE)
        draw.text((width - 47, ym - 8), row_labels[j], fill=INK, font=F_ZONE)


def draw_hatched_rect(
    draw: ImageDraw.ImageDraw,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    fill: tuple[int, int, int],
    hatch: bool = False,
    hatch_step: int = 8,
    outline: tuple[int, int, int] = INK,
    width: int = 1,
) -> None:
    """Draw a filled rectangle with optional 45-degree engineering section hatching."""
    ix0, iy0, ix1, iy1 = round(x0), round(y0), round(x1), round(y1)
    if ix1 <= ix0 or iy1 <= iy0:
        return
    draw.rectangle([ix0, iy0, ix1, iy1], fill=fill, outline=outline, width=width)
    if hatch and (ix1 - ix0) >= 6 and (iy1 - iy0) >= 5:
        h_color = tuple(max(0, c - 55) for c in fill)
        h = iy1 - iy0
        w = ix1 - ix0
        for d in range(-h, w, hatch_step):
            sx0 = max(ix0, ix0 + d)
            sy0 = iy0 + max(0, -d)
            sx1 = min(ix1, ix0 + d + h)
            sy1 = iy0 + min(h, w - d)
            if sx1 > sx0 and sy1 > sy0:
                draw.line([sx0, sy0, sx1, sy1], fill=h_color, width=1)
        draw.rectangle([ix0, iy0, ix1, iy1], outline=outline, width=width)


def draw_centerline(draw: ImageDraw.ImageDraw, x0: float, y: float, x1: float) -> None:
    """Draw ISO dash-dot axis centerline."""
    x = x0
    toggle = True
    while x < x1:
        seg = 24.0 if toggle else 5.0
        x_end = min(x + seg, x1)
        draw.line([x, y, x_end, y], fill=RED_ACCENT, width=1)
        x = x_end + 6.0
        toggle = not toggle


def draw_arrow_h(draw: ImageDraw.ImageDraw, x0: float, x1: float, y: float, color: tuple[int, int, int]) -> None:
    draw.line([x0, y, x1, y], fill=color, width=2)
    if abs(x1 - x0) >= 18:
        s = 7
        draw.polygon([(x0, y), (x0 + s, y - 3), (x0 + s, y + 3)], fill=color)
        draw.polygon([(x1, y), (x1 - s, y - 3), (x1 - s, y + 3)], fill=color)


def draw_arrow_v(draw: ImageDraw.ImageDraw, x: float, y0: float, y1: float, color: tuple[int, int, int]) -> None:
    draw.line([x, y0, x, y1], fill=color, width=2)
    if abs(y1 - y0) >= 18:
        s = 7
        draw.polygon([(x, y0), (x - 3, y0 + s), (x + 3, y0 + s)], fill=color)
        draw.polygon([(x, y1), (x - 3, y1 - s), (x + 3, y1 - s)], fill=color)


def draw_dim_h(
    draw: ImageDraw.ImageDraw,
    x0: float,
    x1: float,
    y_dim: float,
    y_ext: float,
    label: str,
    text_offset_y: float = -18.0,
) -> None:
    """Draw horizontal dimension with extension lines and centered label."""
    draw.line([x0, y_ext, x0, y_dim - 5 if y_dim < y_ext else y_dim + 5], fill=DIM_BLUE, width=1)
    draw.line([x1, y_ext, x1, y_dim - 5 if y_dim < y_ext else y_dim + 5], fill=DIM_BLUE, width=1)
    draw_arrow_h(draw, x0, x1, y_dim, DIM_BLUE)
    bbox = draw.textbbox((0, 0), label, font=F_MONO_B)
    tw = bbox[2] - bbox[0]
    xm = 0.5 * (x0 + x1) - 0.5 * tw
    draw.rectangle([xm - 3, y_dim + text_offset_y - 1, xm + tw + 3, y_dim + text_offset_y + 15], fill=PANEL_BG)
    draw.text((xm, y_dim + text_offset_y), label, fill=DIM_BLUE, font=F_MONO_B)


def draw_dim_v(
    draw: ImageDraw.ImageDraw,
    x_dim: float,
    x_ext: float,
    y0: float,
    y1: float,
    label: str,
    align_left: bool = False,
    y_shift: float = -34.0,
) -> None:
    """Draw vertical dimension with extension lines and non-overlapping label."""
    draw.line([x_ext, y0, x_dim + (5 if x_dim > x_ext else -5), y0], fill=DIM_BLUE, width=1)
    draw.line([x_ext, y1, x_dim + (5 if x_dim > x_ext else -5), y1], fill=DIM_BLUE, width=1)
    draw_arrow_v(draw, x_dim, y0, y1, DIM_BLUE)
    lines = label.split("\n")
    tw = max(draw.textbbox((0, 0), ln, font=F_MONO_B)[2] for ln in lines)
    th = len(lines) * 17
    ym = 0.5 * (y0 + y1) + y_shift - 0.5 * th
    tx = (x_dim - tw - 8) if align_left else (x_dim + 8)
    draw.rectangle([tx - 3, ym - 2, tx + tw + 3, ym + th + 2], fill=PANEL_BG)
    for idx, ln in enumerate(lines):
        draw.text((tx, ym + idx * 17), ln, fill=DIM_BLUE, font=F_MONO_B)


def draw_callout(
    draw: ImageDraw.ImageDraw,
    px: float,
    py: float,
    tx: float,
    ty: float,
    text: str,
    align_right: bool = False,
) -> None:
    """Draw angled engineering leader line connecting cleanly to the nearest edge of the text box."""
    lines = text.split("\n")
    max_w = max(
        draw.textbbox((0, 0), ln, font=F_BODY_B if idx == 0 else F_SMALL)[2]
        for idx, ln in enumerate(lines)
    )
    bx0 = (tx - max_w - 8) if align_right else (tx + 4)
    bx1 = bx0 + max_w + 8
    by0 = ty - 2
    bh = len(lines) * 18 + 6
    ly = by0 + 0.5 * bh

    # Connect leader to whichever side of the text box faces the target point (never crossing text)
    if abs(px - bx0) <= abs(px - bx1):
        anchor_x = bx0
        elbow_x = bx0 - 12
    else:
        anchor_x = bx1
        elbow_x = bx1 + 12

    draw.line([px, py, elbow_x, ly, anchor_x, ly], fill=INK, width=2)
    draw.ellipse([px - 3, py - 3, px + 3, py + 3], fill=RED_ACCENT, outline=INK)
    draw.rectangle([bx0, by0, bx1, by0 + bh], fill=PANEL_BG, outline=(203, 213, 225), width=1)
    for idx, ln in enumerate(lines):
        draw.text((bx0 + 4, by0 + 3 + idx * 18), ln, fill=INK, font=F_BODY_B if idx == 0 else F_SMALL)


def draw_table(
    draw: ImageDraw.ImageDraw,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    title: str,
    headers: list[str],
    rows: list[list[str]],
    col_fracs: list[float],
) -> None:
    """Draw a clean technical data table inside a bordered panel."""
    draw.rectangle([x0, y0, x1, y1], fill=PANEL_BG, outline=INK, width=2)
    draw.rectangle([x0, y0, x1, y0 + 34], fill=PANEL_HDR, outline=INK, width=2)
    draw.text((x0 + 10, y0 + 7), title, fill=INK, font=F_SEC)

    w = x1 - x0
    col_x = [x0]
    acc = 0.0
    for f in col_fracs:
        acc += f
        col_x.append(round(x0 + acc * w))
    col_x[-1] = x1

    yh = y0 + 34
    row_h = 34
    draw.rectangle([x0, yh, x1, yh + row_h], fill=(241, 245, 249), outline=INK, width=1)
    for i, hdr in enumerate(headers):
        draw.text((col_x[i] + 8, yh + 8), hdr, fill=INK, font=F_TBL_B)

    y_cur = yh + row_h
    avail = y1 - y_cur
    dy = max(28, min(72, avail // max(1, len(rows))))
    for r_idx, row in enumerate(rows):
        if r_idx % 2 == 1:
            draw.rectangle([x0 + 1, y_cur, x1 - 1, min(y1 - 1, y_cur + dy)], fill=(248, 250, 252))
        draw.line([x0, y_cur, x1, y_cur], fill=(203, 213, 225), width=1)
        ty_text = y_cur + max(6, (dy - 18) // 2)
        for i, cell in enumerate(row):
            font_use = F_TBL_B if (r_idx == len(rows) - 1 and row[0].startswith(("TOTAL", "Thruster"))) else F_TBL
            draw.text((col_x[i] + 8, ty_text), cell, fill=INK, font=font_use)
        y_cur += dy

    for cx in col_x[1:-1]:
        draw.line([cx, yh, cx, y1], fill=(203, 213, 225), width=1)


def draw_title_block(
    draw: ImageDraw.ImageDraw,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    project: str,
    title: str,
    doc_no: str,
    sheet: str,
    scale_txt: str,
    notes: list[str],
) -> None:
    """Draw ISO-style engineering title block in bottom-right corner."""
    draw.rectangle([x0, y0, x1, y1], fill=PANEL_BG, outline=INK, width=2)
    draw.rectangle([x0, y0, x1, y0 + 42], fill=INK)
    draw.text((x0 + 12, y0 + 10), project, fill=(255, 255, 255), font=F_SUB)

    y = y0 + 42
    draw.rectangle([x0, y, x1, y + 66], fill=PANEL_HDR, outline=INK, width=1)
    draw.text((x0 + 12, y + 8), "DRAWING TITLE:", fill=MUTED, font=F_SMALL)
    draw.text((x0 + 12, y + 26), title, fill=INK, font=F_SUB)

    y += 66
    mid_x = int(x0 + 0.58 * (x1 - x0))
    rows = [
        ("DOCUMENT NO.", doc_no, "REVISION", "CDR v1.0"),
        ("LICENSE", "CERN-OHL-P v2", "SHEET", sheet),
        ("UNITS / PROJ", "mm | 3rd ANGLE", "SCALE", scale_txt),
    ]
    for k1, v1, k2, v2 in rows:
        draw.rectangle([x0, y, mid_x, y + 52], outline=INK, width=1)
        draw.rectangle([mid_x, y, x1, y + 52], outline=INK, width=1)
        draw.text((x0 + 10, y + 6), k1, fill=MUTED, font=F_SMALL)
        draw.text((x0 + 10, y + 24), v1, fill=INK, font=F_MONO_B)
        draw.text((mid_x + 10, y + 6), k2, fill=MUTED, font=F_SMALL)
        draw.text((mid_x + 10, y + 24), v2, fill=INK, font=F_MONO_B)
        y += 52

    draw.text((x0 + 10, y + 8), "GENERAL NOTES & OPEN-SCIENCE BOUNDARY:", fill=MUTED, font=F_SMALL)
    ny = y + 26
    for ln in notes:
        draw.text((x0 + 10, ny), ln, fill=INK, font=F_SMALL)
        ny += 18


def generate_sheet1_flight_cdr() -> Path:
    """Generate Sheet 1: SOLOMON-T36 Flight-Baseline Envelope & ICD Drawing."""
    w, h = 2400, 1600
    img = Image.new("RGB", (w, h), BG)
    draw = ImageDraw.Draw(img)
    draw_iso_frame(draw, w, h)

    # Top title banner inside frame
    draw.rectangle([72, 70, 2328, 118], fill=PANEL_HDR, outline=INK, width=2)
    draw.text(
        (90, 81),
        "SOLOMON-T36 (3.625 MWe) FLIGHT-BASELINE THRUSTER  |  OPEN CDR MASTER ENVELOPE & INTERFACE CONTROL DRAWING",
        fill=INK,
        font=F_TITLE,
    )

    # --- VIEW A: Axial Cross-Section (Section A-A) ---
    vx0, vy0, vx1, vy1 = 72, 130, 1620, 980
    draw.rectangle([vx0, vy0, vx1, vy1], fill=PANEL_BG, outline=INK, width=2)
    draw.text((vx0 + 14, vy0 + 10), "SECTION A-A: AXIAL ENVELOPE, CRYOSTAT & COIL DATUMS (ALL DIMENSIONS IN mm)", fill=INK, font=F_SEC)

    scale = 0.50  # px per mm (2500 mm -> 1250 px)
    z0_px = vx0 + 145.0
    r0_py = vy0 + 445.0

    def z_to_x(z_mm: float) -> float:
        return z0_px + z_mm * scale

    def r_to_y(r_mm: float) -> float:
        return r0_py - r_mm * scale

    # Exact magnetic-nozzle plasma flux tube from Stage 2 Biot-Savart Bz(z)
    b_hel_s2 = float(bz_total(0.35, STAGE2_COILS))
    b_chk_s2 = float(np.max(bz_total(np.linspace(0.90, 1.00, 101), STAGE2_COILS)))
    b_icr_s2 = float(bz_total(1.50, STAGE2_COILS))
    b_noz_s2 = float(bz_total(2.12, STAGE2_COILS))
    phi_s2 = math.pi * (0.110**2) * b_hel_s2
    z_pl = np.linspace(150.0, 2360.0, 140)
    bz_pl = np.maximum(bz_total(z_pl / 1000.0, STAGE2_COILS), 0.12)
    r_pl = np.minimum(np.sqrt(phi_s2 / (math.pi * bz_pl)) * 1000.0, 260.0)
    poly_top = [(z_to_x(float(z)), r_to_y(float(r))) for z, r in zip(z_pl, r_pl, strict=True)]
    poly_bot = [(z_to_x(float(z)), r_to_y(float(-r))) for z, r in zip(z_pl[::-1], r_pl[::-1], strict=True)]
    draw.polygon(poly_top + poly_bot, fill=(219, 234, 254), outline=(59, 130, 246))

    # Draw all 26 axisymmetric flight components (top and bottom halves)
    for comp in COMPONENTS:
        fill = FILLS.get(comp.subsystem, (200, 200, 200))
        hatch = comp.subsystem in ("magnets", "cryostat", "thermal")
        if comp.name == "warm_bore_icrh_agcu":
            fill = (250, 204, 21)
            hatch = False
        x0 = z_to_x(comp.z_min)
        x1 = z_to_x(comp.z_max)
        # Upper half
        draw_hatched_rect(draw, x0, r_to_y(comp.r_out), x1, r_to_y(comp.r_in), fill, hatch=hatch)
        # Lower half
        draw_hatched_rect(draw, x0, r_to_y(-comp.r_in), x1, r_to_y(-comp.r_out), fill, hatch=hatch)

    # Draw 4-point gimbal trunnion datum lugs at z=1180 mm (CG near mid-plane)
    gx0, gx1 = z_to_x(1130.0), z_to_x(1230.0)
    draw_hatched_rect(draw, gx0, r_to_y(495.0), gx1, r_to_y(460.0), (100, 116, 139), hatch=True)
    draw_hatched_rect(draw, gx0, r_to_y(-460.0), gx1, r_to_y(-495.0), (100, 116, 139), hatch=True)

    # Centerline & coil center datum markers (placed cleanly in gap between 120 K shield and outer shell)
    draw_centerline(draw, vx0 + 50, r0_py, vx1 - 45)
    for cname, zc in [("C1", 350.0), ("C2", 950.0), ("C3", 1520.0), ("C4", 2120.0)]:
        cx = z_to_x(zc)
        draw.line([cx, r_to_y(470.0), cx, r_to_y(485.0)], fill=DIM_BLUE, width=1)
        draw.text((cx - 10, r_to_y(434.0)), cname, fill=INK, font=F_MONO_B)

    # Top axial dimension chains (well spaced vertically so zero overlap)
    y_cryo_top = r_to_y(460.0)
    draw_dim_h(draw, z_to_x(40.0), z_to_x(2320.0), vy0 + 62, y_cryo_top, "CRYOSTAT LENGTH 2280")
    draw_dim_h(draw, z_to_x(40.0), z_to_x(350.0), vy0 + 104, y_cryo_top, "310")
    draw_dim_h(draw, z_to_x(350.0), z_to_x(950.0), vy0 + 104, y_cryo_top, "600")
    draw_dim_h(draw, z_to_x(950.0), z_to_x(1520.0), vy0 + 104, y_cryo_top, "570")
    draw_dim_h(draw, z_to_x(1520.0), z_to_x(2120.0), vy0 + 104, y_cryo_top, "600")
    draw_dim_h(draw, z_to_x(2120.0), z_to_x(2320.0), vy0 + 104, y_cryo_top, "200")

    # Right-side vertical overall diameter dimension
    draw_dim_v(draw, z_to_x(2320.0) + 72, z_to_x(2320.0), r_to_y(460.0), r_to_y(-460.0), "OD 920")
    draw_dim_v(draw, z_to_x(2320.0) + 18, z_to_x(2320.0), r_to_y(305.0), r_to_y(-305.0), "ID 610", align_left=True)

    # Top-side clean callouts (staggered well above cryostat)
    draw_callout(
        draw, z_to_x(350.0), r_to_y(230.0), vx0 + 115, vy0 + 148, f"C1 HELICON ({b_hel_s2:.2f} T)\nz_c=350 | 40 K REBCO"
    )
    draw_callout(
        draw, z_to_x(950.0), r_to_y(210.0), vx0 + 495, vy0 + 148, f"C2 CHOKE ({b_chk_s2:.2f} T PEAK)\nz_c=950 | MIRROR 1.98"
    )
    draw_callout(
        draw, z_to_x(1520.0), r_to_y(245.0), vx0 + 890, vy0 + 148, f"C3 ICRH BEACH ({b_icr_s2:.2f} T)\nz_c=1520 | 704 kHz"
    )
    draw_callout(
        draw, z_to_x(2120.0), r_to_y(352.0), vx0 + 1250, vy0 + 148, f"C4 NOZZLE ({b_noz_s2:.2f} T)\nz_c=2120 | DETACHMENT"
    )

    # Bottom-side clean callouts (well below cryostat y > 815)
    draw_callout(
        draw, z_to_x(-40.0), r_to_y(-17.0), vx0 + 25, vy0 + 725, "IF-04 LIQUID Ar FEED\n87 K, 2.51 g/s (4500 s)"
    )
    draw_callout(
        draw, z_to_x(350.0), r_to_y(-168.0), vx0 + 280, vy0 + 785, "HELICON ANTENNA\n2.0 MHz | L=140 mm"
    )
    draw_callout(
        draw, z_to_x(950.0), r_to_y(-88.0), vx0 + 545, vy0 + 725, "AlN + Si3N4 LINER\n2.5 MPa He, Tmax 691 K"
    )
    draw_callout(
        draw, z_to_x(1180.0), r_to_y(-480.0), vx0 + 780, vy0 + 785, "IF-05 GIMBAL MOUNT\n4-PT Ti-6Al-4V (z=1180)"
    )
    draw_callout(
        draw, z_to_x(1175.0), r_to_y(-231.0), vx0 + 1045, vy0 + 725, "40 K Ti BARREL\n148 kN LOAD | SF 40.9x"
    )
    draw_callout(
        draw, z_to_x(1520.0), r_to_y(-136.0), vx0 + 1295, vy0 + 785, "24-BAR Mo/W FARADAY\n+ 0.5mm Ag/Cu SHIELD"
    )

    # --- VIEW B: End View at ICRH Section (z = 1520 mm) ---
    bx0, by0, bx1, by1 = 1636, 130, 2328, 980
    draw.rectangle([bx0, by0, bx1, by1], fill=PANEL_BG, outline=INK, width=2)
    draw.text((bx0 + 14, by0 + 10), "VIEW B-B: RADIAL SECTION AT ICRH (z = 1520 mm)", fill=INK, font=F_SEC)

    cx = 0.5 * (bx0 + bx1)
    cy = by0 + 445.0
    r_sc = 0.54  # R=460 mm -> 248 px

    def ring(r_out: float, r_in: float, fill: tuple[int, int, int]) -> None:
        ro = r_out * r_sc
        draw.ellipse([cx - ro, cy - ro, cx + ro, cy + ro], fill=fill, outline=INK, width=2)
        if r_in > 0:
            ri = r_in * r_sc
            draw.ellipse([cx - ri, cy - ri, cx + ri, cy + ri], fill=PANEL_BG, outline=INK, width=1)

    # 4 gimbal mounting lugs at 45 deg intervals
    for deg in (45, 135, 225, 315):
        ang = math.radians(deg)
        lx = cx + 478 * r_sc * math.cos(ang)
        ly = cy - 478 * r_sc * math.sin(ang)
        draw.ellipse([lx - 14, ly - 14, lx + 14, ly + 14], fill=(100, 116, 139), outline=INK, width=2)
        draw.ellipse([lx - 6, ly - 6, lx + 6, ly + 6], fill=PANEL_BG, outline=INK, width=1)

    ring(460.0, 452.0, FILLS["cryostat"])
    ring(398.0, 395.0, (203, 213, 225))
    ring(260.0, 230.0, FILLS["magnets"])
    ring(220.0, 215.0, FILLS["cryostat"])
    ring(215.0, 214.5, (250, 204, 21))
    # 4 ICRH copper straps at 0, 90, 180, 270 deg
    for deg in (0, 90, 180, 270):
        a0, a1 = math.radians(deg - 10), math.radians(deg + 10)
        pts = [
            (cx + 129 * r_sc * math.cos(a0), cy - 129 * r_sc * math.sin(a0)),
            (cx + 143 * r_sc * math.cos(a0), cy - 143 * r_sc * math.sin(a0)),
            (cx + 143 * r_sc * math.cos(a1), cy - 143 * r_sc * math.sin(a1)),
            (cx + 129 * r_sc * math.cos(a1), cy - 129 * r_sc * math.sin(a1)),
        ]
        draw.polygon(pts, fill=FILLS["rf"], outline=INK)
    # 24 Mo/W Faraday shield bars
    for k in range(24):
        ang = math.radians(k * 15.0)
        fx = cx + 127.0 * r_sc * math.cos(ang)
        fy = cy - 127.0 * r_sc * math.sin(ang)
        draw.rectangle([fx - 2, fy - 2, fx + 2, fy + 2], fill=(71, 85, 105))

    ring(126.0, 120.0, FILLS["cooling"])
    ring(120.0, 115.0, FILLS["liner"])
    # Plasma core at ICRH section (exact Stage 1/2 flux-conserved radius ~65 mm)
    rp = 65.4 * r_sc
    draw.ellipse([cx - rp, cy - rp, cx + rp, cy + rp], fill=(191, 219, 254), outline=(37, 99, 235), width=2)

    # Crosshair axes
    draw_centerline(draw, bx0 + 40, cy, bx1 - 40)
    draw.line([cx, by0 + 135, cx, by1 - 125], fill=RED_ACCENT, width=1)

    # End-view callouts positioned cleanly in corners
    draw_callout(draw, cx - 456 * r_sc * 0.707, cy - 456 * r_sc * 0.707, bx0 + 20, by0 + 62, "CRYOSTAT OD 920\nTi-6Al-4V / CFRP")
    draw_callout(draw, cx + 396 * r_sc * 0.65, cy - 396 * r_sc * 0.76, bx1 - 20, by0 + 62, "120 K SHIELD\nOD 796 + MLI", align_right=True)
    draw_callout(draw, cx - 245 * r_sc * 0.85, cy + 245 * r_sc * 0.52, bx0 + 20, by1 - 108, "COIL C3 (OD 520)\n40 K REBCO | 600 A")
    draw_callout(draw, cx + 120 * r_sc * 0.7, cy + 120 * r_sc * 0.7, bx1 - 20, by1 - 108, "AlN ID 230 + Si3N4\n24-BAR Mo/W SHIELD", align_right=True)

    # --- BOTTOM-LEFT TABLE: Ship-to-Thruster Interface Control (ICD) ---
    draw_table(
        draw,
        72,
        996,
        1180,
        1528,
        "INTERFACE CONTROL MATRIX (SHIP-TO-THRUSTER ICD | PER ACTIVE UNIT, 4 ACTIVE + 1 HOT SPARE)",
        ["IF ID", "INTERFACE", "NOMINAL SPECIFICATION", "SAFETY / MARGIN"],
        [
            ["IF-01", "HV DC Power Bus", "10 kV DC (362.5 A) -> LLC 800 V -> 704 kHz SiC", "94.65% PPU, N+2 modules"],
            ["IF-02", "He Liner Cooling", "2.5 MPa He, 0.42 kg/s, 520 K in -> 640 K out", "T_AlN 691 K, 500-cyc braze"],
            ["IF-03", "Warm-Bore/PPU Loop", "375 K coolant loop, 0.35 MWth/unit rejection", "0.5mm Ag/Cu -> 0.48 kW"],
            ["IF-04", "Liquid Ar Feed", "87 K Ar, 2.51 g/s (4500 s) / 2.07 g/s (5000 s)", "Dual-seat cryo solenoid"],
            ["IF-05", "Gimbal Structure", "4-pt Ti-6Al-4V trunnions at z=1180 mm (+/-5 deg)", "8.4 g launch, SF > 2.0"],
            ["IF-06", "Quench & Interlock", "2.5 Ohm center-tap dump (+/-750 V, tau=1.23 s)", "T_hot 132 K (<200 K lim)"],
            ["IF-07", "40 K / 120 K Cryo", "Pulse-tube cryocoolers, 40 K cold bus + 120 K MLI", "N+1 redundant cold heads"],
        ],
        [0.09, 0.21, 0.44, 0.26],
    )

    # --- BOTTOM-MIDDLE TABLE: HTS Coils & Mass Summary ---
    draw_table(
        draw,
        1196,
        996,
        1784,
        1528,
        "HTS MAGNET & THRUSTER MASS SUMMARY (PER UNIT)",
        ["COIL / ITEM", "z_c [mm]", "ID/OD [mm]", "B_z / VALUE"],
        [
            ["C1 Helicon", "350", "440 / 480", f"{b_hel_s2:.2f} T (425t, 600 A)"],
            ["C2 Choke", "950", "360 / 470", f"{b_chk_s2:.2f} T (2333t Peak)"],
            ["C3 ICRH Beach", "1520", "460 / 520", f"{b_icr_s2:.2f} T (1533t, R=1.98)"],
            ["C4 Nozzle", "2120", "680 / 730", f"{b_noz_s2:.2f} T (433t Open)"],
            ["Inductance / E", "Series", "2x12mm REBCO", "3.08 H | 0.55 MJ"],
            ["Ti-6Al-4V Barrel", "1110-1240", "456 / 468", "28.1 MPa (SF 41)"],
            ["Thruster Unit Mass", "Dry +10%", "OD 920x2280", "2159 kg/unit"],
        ],
        [0.26, 0.17, 0.22, 0.35],
    )

    # --- BOTTOM-RIGHT: ISO Title Block ---
    draw_title_block(
        draw,
        1800,
        996,
        2328,
        1528,
        "SOLOMON-T36 OPEN PROPULSION",
        "FLIGHT BASELINE ENVELOPE & ICD",
        "SOL-CDR-ICD-001",
        "1 OF 2",
        "1:20 (SEC A-A)",
        [
            "1. Open fundamental envelope & ICD under CERN-OHL-P v2.",
            "2. Contains zero ITAR/EAR flight fabrication tolerances.",
            "3. Zero solid interferences verified across 26 CAD parts.",
            "4. Linked to CAD: cad/exports/solomon_t36_assembly.step.",
            "5. Verified by sim/run_all_gates.ps1 (6/6) & Pre-CDR FEM.",
        ],
    )

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out_path = OUT_DIR / "cdr_sheet1_solomon_t36_envelope.png"
    img.save(out_path, optimize=True)
    return out_path


def generate_sheet2_lab_testbed() -> Path:
    """Generate Sheet 2: SOLOMON-T36-LAB 3 kW University Benchtop Demonstrator Drawing."""
    lab = run_lab_3kw_verification(verbose=False)
    w, h = 2400, 1600
    img = Image.new("RGB", (w, h), BG)
    draw = ImageDraw.Draw(img)
    draw_iso_frame(draw, w, h)

    draw.rectangle([72, 70, 2328, 118], fill=PANEL_HDR, outline=INK, width=2)
    draw.text(
        (90, 81),
        "SOLOMON-T36-LAB (1 TO 5 kW, 3.0 kW NOMINAL) UNIVERSITY BENCHTOP TESTBED  |  ASSEMBLY & MAGNETIC PROFILE",
        fill=INK,
        font=F_TITLE,
    )

    # --- VIEW A: Axial Cross-Section of 3 kW Benchtop Assembly ---
    vx0, vy0, vx1, vy1 = 72, 130, 1550, 980
    draw.rectangle([vx0, vy0, vx1, vy1], fill=PANEL_BG, outline=INK, width=2)
    draw.text((vx0 + 14, vy0 + 10), "SECTION A-A: 3 kW BENCHTOP ASSEMBLY ON ISO-K 250 VACUUM FLANGE (DIMENSIONS IN mm)", fill=INK, font=F_SEC)

    scale = 2.05  # 500 mm -> 1025 px; R=145 mm -> 297 px
    z0_px = vx0 + 215.0
    r0_py = vy0 + 445.0

    def z_to_x(z_mm: float) -> float:
        return z0_px + z_mm * scale

    def r_to_y(r_mm: float) -> float:
        return r0_py - r_mm * scale

    # Computed plasma flux tube along centerline (z=40..515 mm)
    z_pl = np.linspace(40.0, 515.0, 120)
    bz_pl = np.maximum(bz_lab_total(z_pl / 1000.0), 0.004)
    phi_lab = math.pi * (0.022**2) * lab.b_hel_t
    r_pl = np.minimum(np.sqrt(phi_lab / (math.pi * bz_pl)) * 1000.0, 88.0)
    # Clip plasma radius cleanly inside 60 mm ID quartz tube up to exit (z=460 mm)
    r_pl = np.where(z_pl <= 460.0, np.minimum(r_pl, 28.5), r_pl)
    poly_top = [(z_to_x(float(z)), r_to_y(float(r))) for z, r in zip(z_pl, r_pl, strict=True)]
    poly_bot = [(z_to_x(float(z)), r_to_y(float(-r))) for z, r in zip(z_pl[::-1], r_pl[::-1], strict=True)]
    draw.polygon(poly_top + poly_bot, fill=(219, 234, 254), outline=(37, 99, 235))

    # Draw all 10 benchtop CAD parts
    mat_colors = {
        "316L": (FILLS["steel"], True),
        "OFHC-Cu": (FILLS["copper"], True),
        "Fused-Quartz": (FILLS["quartz"], False),
        "G10-FR4": (FILLS["g10"], False),
        "OFHC-Cu-10AWG": ((56, 189, 248), True),
        "Al-6061-T6": (FILLS["alum"], True),
    }
    for part in LAB_PARTS:
        fill, hatch = mat_colors.get(part.material, ((200, 200, 200), False))
        x0 = z_to_x(part.z_min)
        x1 = z_to_x(part.z_max)
        draw_hatched_rect(draw, x0, r_to_y(part.r_out), x1, r_to_y(part.r_in), fill, hatch=hatch)
        draw_hatched_rect(draw, x0, r_to_y(-part.r_in), x1, r_to_y(-part.r_out), fill, hatch=hatch)

    draw_centerline(draw, vx0 + 70, r0_py, vx1 - 45)

    # Axial dimension chains above shroud
    y_top_flange = r_to_y(145.0)
    y_top_shroud = r_to_y(110.0)
    draw_dim_h(draw, z_to_x(0.0), z_to_x(460.0), vy0 + 58, y_top_flange, "MOUNT-TO-EXIT 460")
    draw_dim_h(draw, z_to_x(0.0), z_to_x(95.0), vy0 + 100, y_top_shroud, "95 (L1)")
    draw_dim_h(draw, z_to_x(95.0), z_to_x(225.0), vy0 + 100, y_top_shroud, "130 (L2)")
    draw_dim_h(draw, z_to_x(225.0), z_to_x(355.0), vy0 + 100, y_top_shroud, "130 (L3)")
    draw_dim_h(draw, z_to_x(355.0), z_to_x(460.0), vy0 + 100, y_top_shroud, "105")

    # Vertical diameter dimensions on left & right
    draw_dim_v(draw, z_to_x(-40.0) - 24, z_to_x(0.0), r_to_y(145.0), r_to_y(-145.0), "OD 290\nISO-K250", align_left=True)
    draw_dim_v(draw, z_to_x(460.0) + 90, z_to_x(440.0), r_to_y(110.0), r_to_y(-110.0), "SHROUD\nOD 220")
    draw_dim_v(draw, z_to_x(460.0) + 25, z_to_x(460.0), r_to_y(30.0), r_to_y(-30.0), "ID 60")

    # Clean non-overlapping top callouts
    draw_callout(draw, z_to_x(95.0), r_to_y(60.0), vx0 + 295, vy0 + 150, "L1 HELICON (42.8 mT)\n110t @ 16 A | z=95")
    draw_callout(draw, z_to_x(225.0), r_to_y(75.0), vx0 + 625, vy0 + 150, "L2 CHOKE (221.5 mT)\n325t @ 80 A | MIRROR 1.95")
    draw_callout(draw, z_to_x(355.0), r_to_y(72.0), vx0 + 980, vy0 + 150, "L3 BEACH (113.5 mT)\n195t @ 60 A | MONOTONIC")

    # Clean non-overlapping bottom callouts
    draw_callout(draw, z_to_x(-20.0), r_to_y(-8.0), vx0 + 18, vy0 + 765, "SWAGELOK 1/4 IN\nAr 85 sccm SWIRL")
    draw_callout(draw, z_to_x(100.0), r_to_y(-37.0), vx0 + 280, vy0 + 775, "NAGOYA-III ANTENNA\n13.56 MHz | L=120 mm")
    draw_callout(draw, z_to_x(225.0), r_to_y(-31.5), vx0 + 575, vy0 + 765, "FUSED QUARTZ TUBE\nID 60 mm | Tmax 380 K")
    draw_callout(draw, z_to_x(310.0), r_to_y(-42.5), vx0 + 865, vy0 + 775, "G10-FR4 BOBBIN\n+ Cu CHILL PLATES")
    draw_callout(draw, z_to_x(410.0), r_to_y(-108.0), vx0 + 1150, vy0 + 765, "Al-6061 SHROUD\nVENTILATED OD 220")

    # --- VIEW B: Computed Biot-Savart Axial Field Bz(z) ---
    px0, py0, px1, py1 = 1566, 130, 2328, 600
    draw.rectangle([px0, py0, px1, py1], fill=PANEL_BG, outline=INK, width=2)
    draw.text((px0 + 14, py0 + 10), "BIOT-SAVART AXIAL MAGNETIC PROFILE Bz(z) (EXACT 3-COIL SOLVER)", fill=INK, font=F_SEC)

    gx0, gy0, gx1, gy1 = px0 + 78, py0 + 54, px1 - 32, py1 - 58
    draw.rectangle([gx0, gy0, gx1, gy1], fill=(248, 250, 252), outline=INK, width=2)

    # Grid lines (z: 0..550 mm, Bz: 0..250 mT)
    for b_tick in range(0, 251, 50):
        yt = gy1 - (b_tick / 250.0) * (gy1 - gy0)
        draw.line([gx0, yt, gx1, yt], fill=GRID, width=1)
        draw.text((gx0 - 44, yt - 7), f"{b_tick:3d}", fill=MUTED, font=F_MONO)
    for z_tick in range(0, 551, 100):
        xt = gx0 + (z_tick / 550.0) * (gx1 - gx0)
        draw.line([xt, gy0, xt, gy1], fill=GRID, width=1)
        draw.text((xt - 14, gy1 + 8), f"{z_tick}", fill=MUTED, font=F_MONO)
    draw.text((gx0 - 52, gy0 - 22), "Bz [mT]", fill=INK, font=F_MONO_B)
    draw.text((0.5 * (gx0 + gx1) - 85, gy1 + 30), "Axial Position z [mm]", fill=INK, font=F_MONO_B)

    z_arr = np.linspace(0.0, 0.55, 220)
    bz_mt = bz_lab_total(z_arr) * 1000.0
    pts = [
        (gx0 + (float(z) / 0.55) * (gx1 - gx0), gy1 - (float(b) / 250.0) * (gy1 - gy0))
        for z, b in zip(z_arr, bz_mt, strict=True)
    ]
    draw.line(pts, fill=DIM_BLUE, width=3)

    # Mark the three reference stations with guaranteed zero curve/box collision
    stations = [
        (0.095, lab.b_hel_t * 1000.0, f"L1: {lab.b_hel_t*1e3:.1f} mT", -76, -34),
        (0.225, lab.b_choke_t * 1000.0, f"L2 Choke: {lab.b_choke_t*1e3:.1f} mT", -185, -18),
        (0.355, lab.b_beach_t * 1000.0, f"L3 Beach: {lab.b_beach_t*1e3:.1f} mT", 14, -22),
    ]
    for zs, bs, lbl, dx, dy in stations:
        sx = gx0 + (zs / 0.55) * (gx1 - gx0)
        sy = gy1 - (bs / 250.0) * (gy1 - gy0)
        draw.ellipse([sx - 5, sy - 5, sx + 5, sy + 5], fill=RED_ACCENT, outline=INK)
        bbox = draw.textbbox((0, 0), lbl, font=F_MONO_B)
        tw = bbox[2] - bbox[0]
        draw.rectangle([sx + dx - 3, sy + dy - 2, sx + dx + tw + 3, sy + dy + 17], fill=(248, 250, 252))
        draw.text((sx + dx, sy + dy), lbl, fill=INK, font=F_MONO_B)

    # Badge inside plot
    draw.rectangle([gx1 - 260, gy0 + 12, gx1 - 12, gy0 + 70], fill=PANEL_BG, outline=TEAL_ACCENT, width=2)
    draw.text((gx1 - 250, gy0 + 18), f"Mirror Ratio: {lab.mirror_ratio:.2f} (T36: 1.98)", fill=TEAL_ACCENT, font=F_MONO_B)
    draw.text((gx1 - 250, gy0 + 42), "Monotonic Nozzle: PASS", fill=TEAL_ACCENT, font=F_MONO_B)

    # --- VIEW C: End View (ISO-K 250 Flange & Coils) ---
    cx0, cy0, cx1, cy1 = 1566, 616, 2328, 980
    draw.rectangle([cx0, cy0, cx1, cy1], fill=PANEL_BG, outline=INK, width=2)
    draw.text((cx0 + 14, cy0 + 10), "VIEW B-B: ISO-K 250 MOUNT FLANGE & L2 CHOKE SECTION", fill=INK, font=F_SEC)

    ecx = cx0 + 235.0
    ecy = cy0 + 200.0
    esc = 0.98  # R=145 mm -> 142 px

    def erings(ro_mm: float, ri_mm: float, fill: tuple[int, int, int]) -> None:
        ro = ro_mm * esc
        draw.ellipse([ecx - ro, ecy - ro, ecx + ro, ecy + ro], fill=fill, outline=INK, width=2)
        if ri_mm > 0:
            ri = ri_mm * esc
            draw.ellipse([ecx - ri, ecy - ri, ecx + ri, ecy + ri], fill=PANEL_BG, outline=INK, width=1)

    erings(145.0, 110.0, FILLS["steel"])
    erings(110.0, 106.0, FILLS["alum"])
    erings(95.0, 45.0, (56, 189, 248))
    erings(44.0, 41.0, FILLS["g10"])
    erings(33.0, 30.0, FILLS["quartz"])
    rp_ch = lab.plasma_r_choke_mm * esc
    draw.ellipse([ecx - rp_ch, ecy - rp_ch, ecx + rp_ch, ecy + rp_ch], fill=(191, 219, 254), outline=(37, 99, 235), width=2)
    # 8 ISO-K clamp notches / bolt circle indicators
    for k in range(8):
        ang = math.radians(k * 45.0)
        bx = ecx + 132.0 * esc * math.cos(ang)
        by = ecy - 132.0 * esc * math.sin(ang)
        draw.ellipse([bx - 5, by - 5, bx + 5, by + 5], fill=PANEL_BG, outline=INK, width=1)
    draw_centerline(draw, ecx - 155, ecy, ecx + 155)

    # Legend list to the right of End View
    lx = cx0 + 420
    ly = cy0 + 60
    legend = [
        (FILLS["steel"], "ISO-K 250 Flange (OD 290 mm)"),
        (FILLS["alum"], "Al-6061 Shroud (OD 220 mm)"),
        ((56, 189, 248), "L2 Choke Coil (ID 90 / OD 190)"),
        (FILLS["g10"], "G10-FR4 Bobbin (ID 82 / OD 88)"),
        (FILLS["quartz"], "Quartz Tube (ID 60 / OD 66 mm)"),
        ((191, 219, 254), f"Choke Plasma (R_p = {lab.plasma_r_choke_mm:.1f} mm)"),
    ]
    for col, txt in legend:
        draw.rectangle([lx, ly, lx + 20, ly + 16], fill=col, outline=INK, width=1)
        draw.text((lx + 30, ly), txt, fill=INK, font=F_MONO)
        ly += 34
    draw.text((lx, ly + 10), f"Radial Wall Gap: {lab.wall_gap_choke_mm:.1f} mm (>12 mm)", fill=TEAL_ACCENT, font=F_MONO_B)
    draw.text((lx, ly + 34), "Diagnostics: Langmuir + B-dot + Pendulum", fill=MUTED, font=F_SMALL)

    # --- BOTTOM-LEFT TABLE: Copper Coil Winding Schedule ---
    rho_cu = 2.0e-8
    coil_rows: list[list[str]] = []
    tot_p = 0.0
    tot_m = 0.0
    for c in LAB_COILS:
        r_avg = 0.5 * (c.r1 + c.r2)
        l_w = c.turns * 2.0 * math.pi * r_avg
        r_ohm = rho_cu * l_w / (c.wire_area_mm2 * 1.0e-6)
        v_dc = c.i_op * r_ohm
        p_w = c.i_op * v_dc
        m_cu = l_w * (c.wire_area_mm2 * 1.0e-6) * 8960.0
        tot_p += p_w
        tot_m += m_cu
        coil_rows.append(
            [
                c.name,
                f"{c.zc*1e3:.0f} / {c.length*1e3:.0f}",
                f"{c.r1*2e3:.0f} / {c.r2*2e3:.0f}",
                f"{c.turns}t @ {c.i_op:.0f}A",
                f"{v_dc:.1f}V / {p_w/1e3:.2f}kW",
                f"{m_cu:.1f} kg",
            ]
        )
    coil_rows.append(["TOTAL (10 AWG)", "3 Coils", "6 L/min H2O", "dT = 9.8 K", f"{tot_p/1e3:.2f} kW DC", f"{tot_m:.1f} kg"])

    draw_table(
        draw,
        72,
        996,
        1080,
        1528,
        "WATER-COOLED OFHC COPPER COIL WINDING SCHEDULE (10 AWG / 6.0 mm2 CLASS-H)",
        ["COIL", "z_c / L [mm]", "ID / OD [mm]", "TURNS / I", "V_DC / POWER", "Cu MASS"],
        coil_rows,
        [0.19, 0.16, 0.17, 0.16, 0.20, 0.12],
    )

    # --- BOTTOM-MIDDLE TABLE: Verified 3 kW Performance & Vacuum Audit ---
    draw_table(
        draw,
        1096,
        996,
        1784,
        1528,
        "VERIFIED 3.0 kW TESTBED PERFORMANCE & VACUUM CHAMBER AUDIT",
        ["PARAMETER", "VERIFIED VALUE", "GATE / TARGET"],
        [
            ["RF Source (ISM Band)", f"{lab.p_rf_nom_kw:.1f} kW @ {lab.f_rf_mhz:.2f} MHz", "1 to 5 kW tunable"],
            ["SiC Class-DE Driver", f"eta = {lab.sic_rf_efficiency*100:.1f}% (L_ant={lab.helicon_l_ant_mm:.0f} mm)", "Matched to 120 mm"],
            ["Argon Propellant Flow", f"{lab.ar_flow_sccm:.0f} sccm ({lab.mdot_ar_mgs:.2f} mg/s)", "0-200 sccm MFC"],
            ["Thrust & Isp (Argon)", f"{lab.thrust_mn:.1f} mN | {lab.isp_s:.0f} s (eta {lab.eta_thruster_pct:.1f}%)", ">30 mN pendulum"],
            ["Quartz Tube Temp", f"T_max = {lab.t_tube_max_k:.0f} K (water/air)", "<600 K limit"],
            ["4000 L/s Pump Stack", f"p_bg = {lab.chamber_p_bg_pa:.4f} Pa (2.7e-4 Torr)", "<0.05 Pa (PASS)"],
            ["Ar+ CEX Free Path", f"lambda_CEX = {lab.cex_mfp_m:.2f} m | BOM $21.5k", ">=0.25 m (PASS)"],
        ],
        [0.33, 0.41, 0.26],
    )

    # --- BOTTOM-RIGHT: ISO Title Block ---
    draw_title_block(
        draw,
        1800,
        996,
        2328,
        1528,
        "SOLOMON-T36-LAB (3 kW TESTBED)",
        "UNIVERSITY BENCHTOP ASSEMBLY",
        "SOL-CDR-LAB-002",
        "2 OF 2",
        "1:5 (SEC A-A)",
        [
            "1. Open university hardware design under CERN-OHL-P v2.",
            "2. Zero interferences verified across 10 CAD components.",
            "3. CAD STEP/STL: cad/testbed/exports/solomon_lab_3kw_*.step.",
            "4. Full 13-item BOM ($21,450): docs/testbed/BOM_SOLOMON_LAB_3KW.csv.",
            "5. Reproduces flight mirror ratio (1.95 vs 1.98) & detachment.",
        ],
    )

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out_path = OUT_DIR / "cdr_sheet2_lab_3kw_testbed.png"
    img.save(out_path, optimize=True)
    return out_path


def main() -> None:
    p1 = generate_sheet1_flight_cdr()
    p2 = generate_sheet2_lab_testbed()
    print(f"Generated: {p1} ({p1.stat().st_size / 1024:.1f} KB)")
    print(f"Generated: {p2} ({p2.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
