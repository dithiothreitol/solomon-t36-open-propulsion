"""Generate 2-sheet ISO Mechanical & Structural Engineering Blueprints for SOLOMON-T200-EM.

Outputs:
- docs/assets/t200_sheet1_assembly_cross_section.png (2400 x 1500 px)
- docs/assets/t200_sheet2_structural_details.png     (2400 x 1500 px)
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "sim" / "trl_flight_200kw"))

from solver_t200_structural import run_t200_structural_design  # noqa: E402

OUT_S1 = ROOT / "docs" / "assets" / "t200_sheet1_assembly_cross_section.png"
OUT_S2 = ROOT / "docs" / "assets" / "t200_sheet2_structural_details.png"

BG = (250, 251, 253)
PANEL = (255, 255, 255)
INK = (15, 23, 42)
MUTED = (71, 85, 105)
GRID = (226, 232, 240)
HDR = (226, 235, 248)
BLUE = (29, 78, 216)
TEAL = (15, 118, 110)
GREEN = (21, 128, 61)
GREEN_BG = (220, 252, 231)
AMBER = (194, 100, 10)
AMBER_BG = (254, 243, 199)
RED = (185, 28, 28)
TI_COL = (148, 163, 184)
TI_DARK = (92, 104, 120)
REBCO_COL = (217, 119, 32)
ALN_COL = (232, 236, 242)
SI3N4_COL = (96, 148, 180)
CU_A_COL = (234, 138, 60)
CU_B_COL = (180, 96, 36)
MO_COL = (51, 65, 85)
G10_COL = (46, 152, 82)
GOLD_COL = (224, 182, 52)
CRYO_COL = (72, 116, 168)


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


F_TITLE = _font(24, bold=True)
F_HDR = _font(17, bold=True)
F_SUB = _font(14, bold=True)
F_MONO = _font(13, bold=False, mono=True)
F_MONO_B = _font(13, bold=True, mono=True)
F_SM = _font(11, bold=True, mono=True)


def draw_frame(draw: ImageDraw.ImageDraw, w: int, h: int, dwg_id: str, title: str, subtitle: str) -> None:
    draw.rectangle([16, 16, w - 16, h - 16], fill=PANEL, outline=INK, width=3)
    draw.rectangle([22, 22, w - 22, h - 22], outline=INK, width=1)
    # Top blueprint bar
    draw.rectangle([22, 22, w - 22, 84], fill=INK)
    draw.text((40, 30), f"{dwg_id}  |  {title}", fill=(255, 255, 255), font=F_TITLE)
    draw.text((40, 60), subtitle, fill=(203, 213, 225), font=F_MONO)


def draw_dim_h(
    draw: ImageDraw.ImageDraw, x0: int, x1: int, y: int, label: str, y_ext_from: int
) -> None:
    draw.line([(x0, y_ext_from), (x0, y + 6)], fill=MUTED, width=1)
    draw.line([(x1, y_ext_from), (x1, y + 6)], fill=MUTED, width=1)
    draw.line([(x0, y), (x1, y)], fill=INK, width=2)
    draw.polygon([(x0, y), (x0 + 9, y - 4), (x0 + 9, y + 4)], fill=INK)
    draw.polygon([(x1, y), (x1 - 9, y - 4), (x1 - 9, y + 4)], fill=INK)
    xm = (x0 + x1) // 2
    draw.rectangle([xm - 64, y - 10, xm + 64, y + 10], fill=PANEL)
    draw.text((xm - 56, y - 8), label, fill=INK, font=F_MONO_B)


def draw_dim_v(
    draw: ImageDraw.ImageDraw, x: int, y0: int, y1: int, label: str, x_ext_from: int
) -> None:
    draw.line([(x_ext_from, y0), (x + 6, y0)], fill=MUTED, width=1)
    draw.line([(x_ext_from, y1), (x + 6, y1)], fill=MUTED, width=1)
    draw.line([(x, y0), (x, y1)], fill=INK, width=2)
    draw.polygon([(x, y0), (x - 4, y0 + 9), (x + 4, y0 + 9)], fill=INK)
    draw.polygon([(x, y1), (x - 4, y1 - 9), (x + 4, y1 - 9)], fill=INK)
    ym = (y0 + y1) // 2
    draw.rectangle([x - 46, ym - 10, x + 46, ym + 10], fill=PANEL)
    draw.text((x - 40, ym - 8), label, fill=INK, font=F_MONO_B)


def draw_callout(
    draw: ImageDraw.ImageDraw,
    px: int,
    py: int,
    lx: int,
    ly: int,
    tag: str,
    text: str,
    align_right: bool = False,
) -> None:
    draw.line([(px, py), (lx, ly)], fill=INK, width=2)
    draw.ellipse([px - 4, py - 4, px + 4, py + 4], fill=RED, outline=INK)
    draw.ellipse([lx - 13, ly - 13, lx + 13, ly + 13], fill=INK)
    draw.text((lx - (8 if len(tag) > 1 else 4), ly - 7), tag, fill=(255, 255, 255), font=F_SM)
    if align_right:
        draw.text((lx - 210, ly - 8), text, fill=INK, font=F_MONO_B)
    else:
        draw.text((lx + 18, ly - 8), text, fill=INK, font=F_MONO_B)


def generate_sheet1() -> Path:
    """Sheet 1: Master Axial Cross-Section, Front/Rear End Views, and Structural Title Block."""
    st = run_t200_structural_design(verbose=False)
    w, h = 2400, 1500
    img = Image.new("RGB", (w, h), BG)
    draw = ImageDraw.Draw(img)

    draw_frame(
        draw,
        w,
        h,
        "SOL-T200-DWG-001 (SHEET 1/2)",
        "SOLOMON-T200-EM (200 kWe) MECHANICAL ASSEMBLY & INTERFACE DRAWING",
        "ALL DIMENSIONS IN mm  |  THIRD-ANGLE ISO PROJECTION  |  TRL 5-9 FLIGHT BRIDGE  |  CERN-OHL-P v2",
    )

    # ------------------------------------------------------------------
    # LEFT VIEW: FULL AXIAL CROSS-SECTION (z in [-180..1360] mm, r in [-365..+365] mm)
    # ------------------------------------------------------------------
    vx0, vy0, vx1, vy1 = 36, 98, 1650, 1140
    draw.rectangle([vx0, vy0, vx1, vy1], fill=PANEL, outline=INK, width=2)
    draw.rectangle([vx0, vy0, vx1, vy0 + 34], fill=HDR, outline=INK, width=2)
    draw.text((vx0 + 14, vy0 + 7), "VIEW A-A: AXIAL FULL CROSS-SECTION (SCALE 1 : 1.15, z DATUM AT FRONT FLANGE = 40 mm)", fill=INK, font=F_HDR)

    scale = 0.86  # px per mm
    ox = vx0 + 235  # z = 0 mm pixel x
    oy = vy0 + 535  # r = 0 mm centerline pixel y

    def mp(z_mm: float, r_mm: float) -> tuple[int, int]:
        return int(ox + z_mm * scale), int(oy - r_mm * scale)

    def rect_sym(z0: float, z1: float, r0: float, r1: float, fill: tuple[int, int, int], outline: tuple[int, int, int] = INK) -> None:
        # Upper half (+r) and lower half (-r)
        p0, p1 = mp(z0, r1), mp(z1, r0)
        draw.rectangle([p0[0], p0[1], p1[0], p1[1]], fill=fill, outline=outline, width=1)
        q0, q1 = mp(z0, -r0), mp(z1, -r1)
        draw.rectangle([q0[0], q0[1], q1[0], q1[1]], fill=fill, outline=outline, width=1)

    def poly_sym(pts_zr: list[tuple[float, float]], fill: tuple[int, int, int]) -> None:
        draw.polygon([mp(z, r) for z, r in pts_zr], fill=fill, outline=INK)
        draw.polygon([mp(z, -r) for z, r in pts_zr], fill=fill, outline=INK)

    # Centerline dashed axis
    for x in range(vx0 + 30, vx1 - 30, 22):
        draw.line([(x, oy), (min(x + 12, vx1 - 30), oy)], fill=RED, width=1)

    # Shaded plasma core envelope (blue glow inside AlN bore)
    plasma_pts = [
        (80, 0), (80, 42), (420, 42), (560, 18), (870, 25), (1100, 46), (1320, 115),
        (1320, -115), (1100, -46), (870, -25), (560, -18), (420, -42), (80, -42),
    ]
    draw.polygon([mp(z, r) for z, r in plasma_pts], fill=(219, 234, 254), outline=(59, 130, 246))

    # 1. Propellant inlet, vaporizer, swirl manifold, W-25Re back-plate
    rect_sym(-120, 10, 8, 12, TI_COL)
    rect_sym(10, 52, 12, 34, CU_A_COL)
    draw.rectangle([mp(52, 72)[0], mp(52, 72)[1], mp(76, -72)[0], mp(76, -72)[1]], fill=TI_DARK, outline=INK)
    draw.rectangle([mp(76, 68)[0], mp(76, 68)[1], mp(80, -68)[0], mp(80, -68)[1]], fill=MO_COL, outline=INK)

    # 2. AlN 4 mm ceramic liner & Si3N4 cooling jacket + conical transitions
    poly_sym([(80, 68), (420, 68), (455, 44), (665, 44), (705, 78), (1100, 78), (1100, 82), (705, 82), (665, 48), (455, 48), (420, 72), (80, 72)], ALN_COL)
    poly_sym([(80, 72), (420, 72), (455, 48), (665, 48), (705, 82), (1100, 82), (1100, 88), (705, 88), (665, 54), (455, 54), (420, 78), (80, 78)], SI3N4_COL)
    rect_sym(80, 112, 78, 93, TI_COL)
    rect_sym(1068, 1100, 88, 102, TI_COL)

    # 3. RF Antennas & 24-Bar Mo/W Faraday Shield
    rect_sym(155, 285, 80, 88, CU_A_COL)
    rect_sym(712, 724, 88, 92.5, ALN_COL)
    rect_sym(1028, 1040, 88, 92.5, ALN_COL)
    rect_sym(724, 1028, 89, 91.5, MO_COL)
    rect_sym(735, 1020, 93, 97.5, CU_A_COL)
    rect_sym(750, 1005, 99, 103.5, CU_B_COL)

    # 4. Stepped Warm Bore + 0.5 mm Ag-Cu RF Shield
    poly_sym([(40, 97), (430, 97), (450, 84), (670, 84), (695, 110), (1065, 110), (1090, 144), (1340, 144),
              (1340, 148), (1090, 148), (1065, 114), (695, 114), (670, 88), (450, 88), (430, 101), (40, 101)], TI_COL)
    rect_sym(695, 1065, 108.5, 110, GOLD_COL)

    # 5. Four 45 K HTS REBCO Coils + Flanged Ti-6Al-4V Bobbins + Compression Barrel + Tie-Rods
    coils = [
        (130, 310, 115, 135, 111, 145, 8),
        (460, 660, 105, 175, 101, 185, 10),
        (710, 1030, 125, 165, 121, 185, 10),
        (1080, 1240, 160, 185, 156, 193, 8),
    ]
    for z0, z1, r1, r2, rb_in, rb_fl, tf in coils:
        rect_sym(z0 - tf, z1 + tf, rb_in, r1, TI_COL)
        rect_sym(z0 - tf, z0, rb_in, rb_fl, TI_COL)
        rect_sym(z1, z1 + tf, rb_in, rb_fl, TI_COL)
        rect_sym(z0, z1, r1, r2, REBCO_COL)
    rect_sym(318, 450, 138, 144, TI_DARK)
    rect_sym(670, 700, 175, 183, TI_DARK)
    rect_sym(1040, 1072, 177, 183, TI_DARK)
    rect_sym(675, 695, 183, 197, TI_COL)  # Strut collar
    rect_sym(450, 1248, 187, 193, (203, 213, 225))  # Tie-rods

    # 6. 6x G10-FR4 V-Truss Cryogenic Struts (projected in plane)
    for sign in (1.0, -1.0):
        draw.line([mp(685, sign * 197), mp(515, sign * 290)], fill=G10_COL, width=9)
        draw.line([mp(685, sign * 197), mp(855, sign * 290)], fill=G10_COL, width=9)

    # 7. 140 K Shield, Outer Ti-6Al-4V Cryostat, 24-Bolt Flanges, Gimbal Ring, and LPTC-NG Coolers
    rect_sym(68, 1312, 248, 251, GOLD_COL)
    rect_sym(56, 1324, 290, 295, TI_DARK)
    rect_sym(40, 56, 97, 318, TI_COL)
    rect_sym(1324, 1340, 144, 318, TI_COL)
    rect_sym(30, 40, 300, 312, MO_COL)  # Front M10 bolt heads
    rect_sym(1340, 1350, 300, 312, MO_COL)  # Rear M10 bolt heads
    # Gimbal ring & pins at z = 635 mm
    rect_sym(595, 675, 295, 314, TI_COL)
    rect_sym(613, 657, 314, 362, TI_DARK)
    # 3x LPTC-NG cryocoolers on upstream flange (top & bottom projected)
    draw.rectangle([mp(-175, 246)[0], mp(-175, 246)[1], mp(40, 154)[0], mp(40, 154)[1]], fill=CRYO_COL, outline=INK, width=2)
    draw.rectangle([mp(-175, -154)[0], mp(-175, -154)[1], mp(40, -246)[0], mp(40, -246)[1]], fill=CRYO_COL, outline=INK, width=2)
    # Radial RF feedthrough port at z = 880 mm (bottom)
    draw.rectangle([mp(860, -295)[0], mp(860, -295)[1], mp(900, -342)[0], mp(900, -342)[1]], fill=CU_A_COL, outline=INK, width=2)

    # CoM crosshair marker at z = 634.1 mm
    cx_com, cy_com = mp(st.z_com_m * 1000.0, 0.0)
    draw.ellipse([cx_com - 10, cy_com - 10, cx_com + 10, cy_com + 10], outline=RED, width=3)
    draw.line([(cx_com, vy0 + 50), (cx_com, vy1 - 65)], fill=RED, width=1)

    # Clean non-overlapping Dimension Lines
    draw_dim_h(draw, mp(-175, 0)[0], mp(1350, 0)[0], vy1 - 32, "1525 mm OVERALL", mp(1350, -318)[1])
    draw_dim_h(draw, mp(40, 0)[0], mp(1340, 0)[0], vy1 - 66, "1300 mm CRYOSTAT", mp(1340, -318)[1])
    draw_dim_v(draw, vx1 - 62, mp(1340, 295)[1], mp(1340, -295)[1], "OD 590 mm", mp(1340, 295)[0])

    # Crisp numbered Callouts (upper row & lower row, cleanly outside body)
    draw_callout(draw, *mp(-60, 200), vx0 + 50, vy0 + 82, "1", "3x TRL 9 LPTC-NG (45 K)")
    draw_callout(draw, *mp(220, 125), vx0 + 365, vy0 + 82, "2", "M1-M4 REBCO Coils + Ti Bobbins")
    draw_callout(draw, *mp(635, 345), vx0 + 755, vy0 + 82, "3", "4-Pt Gimbal @ z_CoM=635 mm")
    draw_callout(draw, *mp(770, 240), vx0 + 1110, vy0 + 82, "4", "6x G10-FR4 Cryo Struts (42 deg)")

    draw_callout(draw, *mp(220, -84), vx0 + 50, vy1 - 120, "5", "Helicon Nagoya-III + AlN Liner")
    draw_callout(draw, *mp(685, -180), vx0 + 440, vy1 - 120, "6", "M2-M3 Barrel (69.2 kN) + 12x Tie-Rods")
    draw_callout(draw, *mp(880, -330), vx0 + 890, vy1 - 120, "7", "Isolated 2-Ph ICRH + RF Feedthrough")
    draw_callout(draw, *mp(1332, -306), vx0 + 1295, vy1 - 120, "8", "24x M10 Helicoflex Flange")

    # ------------------------------------------------------------------
    # RIGHT PANELS: UPSTREAM END VIEW (TOP) & NOZZLE END VIEW (BOTTOM)
    # ------------------------------------------------------------------
    rx0, rx1 = 1668, w - 36
    # Top-Right: Front / Upstream View (z = -175 looking +Z)
    draw.rectangle([rx0, vy0, rx1, 610], fill=PANEL, outline=INK, width=2)
    draw.rectangle([rx0, vy0, rx1, vy0 + 34], fill=HDR, outline=INK, width=2)
    draw.text((rx0 + 14, vy0 + 7), "VIEW B: UPSTREAM FLANGE (3x LPTC-NG & 24x M10)", fill=INK, font=F_HDR)

    cx_f, cy_f = (rx0 + rx1) // 2, 372
    sc_e = 0.54
    for r_mm, col in ((318, TI_COL), (295, TI_DARK), (251, GOLD_COL), (97, PANEL), (34, CU_A_COL), (12, TI_COL)):
        rr = int(r_mm * sc_e)
        draw.ellipse([cx_f - rr, cy_f - rr, cx_f + rr, cy_f + rr], fill=col, outline=INK, width=2 if r_mm > 200 else 1)
    # 24 M10 bolt circle
    for k in range(24):
        ang = 2.0 * math.pi * k / 24.0
        bx = int(cx_f + 306 * sc_e * math.cos(ang))
        by = int(cy_f - 306 * sc_e * math.sin(ang))
        draw.ellipse([bx - 3, by - 3, bx + 3, by + 3], fill=MO_COL)
    # 3x LPTC-NG cryocoolers at 120 deg
    for k in range(3):
        ang = math.radians(k * 120.0 + 180.0)
        kx = int(cx_f + 200 * sc_e * math.cos(ang))
        ky = int(cy_f - 200 * sc_e * math.sin(ang))
        kr = int(50 * sc_e)
        draw.ellipse([kx - kr, ky - kr, kx + kr, ky + kr], fill=CRYO_COL, outline=INK, width=2)
        draw.text((kx - 16, ky - 6), f"CC{k+1}", fill=(255, 255, 255), font=F_SM)
    # 4-point gimbal trunnions
    for deg in (0, 90, 180, 270):
        ang = math.radians(deg)
        x1, y1 = int(cx_f + 314 * sc_e * math.cos(ang)), int(cy_f - 314 * sc_e * math.sin(ang))
        x2, y2 = int(cx_f + 362 * sc_e * math.cos(ang)), int(cy_f - 362 * sc_e * math.sin(ang))
        draw.line([(x1, y1), (x2, y2)], fill=TI_DARK, width=12)
    draw.text((rx0 + 16, 582), "24x M10 A286 BCD=612 mm | 3x LPTC-NG @ 120 deg | 4x Gimbal", fill=MUTED, font=F_MONO)

    # Middle-Right: Rear / Nozzle Cross-Section View (z = 870 ICRH plane)
    draw.rectangle([rx0, 628, rx1, vy1], fill=PANEL, outline=INK, width=2)
    draw.rectangle([rx0, 628, rx1, 662], fill=HDR, outline=INK, width=2)
    draw.text((rx0 + 14, 635), "SECTION C-C: ICRH PLANE (z = 870 mm, ISOLATED PHASES)", fill=INK, font=F_HDR)

    cx_r, cy_r = (rx0 + rx1) // 2, 888
    for r_mm, col in ((295, TI_DARK), (251, GOLD_COL), (185, TI_COL), (165, REBCO_COL), (125, TI_COL), (114, TI_DARK), (109.5, PANEL), (88, SI3N4_COL), (82, ALN_COL), (78, (219, 234, 254))):
        rr = int(r_mm * sc_e)
        draw.ellipse([cx_r - rr, cy_r - rr, cx_r + rr, cy_r + rr], fill=col, outline=INK, width=1)
    # 24 Faraday bars around R = 90.25 mm
    for k in range(24):
        ang = 2.0 * math.pi * k / 24.0
        fx = int(cx_r + 90.25 * sc_e * math.cos(ang))
        fy = int(cy_r - 90.25 * sc_e * math.sin(ang))
        draw.ellipse([fx - 2, fy - 2, fx + 2, fy + 2], fill=MO_COL)
    # Isolated Phase A (0/180) & Phase B (90/270) straps
    for deg, r_s, col in ((0, 95.25, CU_A_COL), (180, 95.25, CU_A_COL), (90, 101.25, CU_B_COL), (270, 101.25, CU_B_COL)):
        ang = math.radians(deg)
        sx, sy = int(cx_r + r_s * sc_e * math.cos(ang)), int(cy_r - r_s * sc_e * math.sin(ang))
        draw.rectangle([sx - 6, sy - 6, sx + 6, sy + 6], fill=col, outline=INK)
    # 12x M10 Tie-Rods @ R = 190 mm
    for k in range(12):
        ang = 2.0 * math.pi * k / 12.0
        tx, ty = int(cx_r + 190 * sc_e * math.cos(ang)), int(cy_r - 190 * sc_e * math.sin(ang))
        draw.ellipse([tx - 3, ty - 3, tx + 3, ty + 3], fill=INK)
    draw.text((rx0 + 16, vy1 - 28), "Ph A r=95.3 | Ph B r=101.3 | 24x Mo Bars | 12x M10 Tie-Rods", fill=MUTED, font=F_MONO)

    # ------------------------------------------------------------------
    # BOTTOM STRIP: VERIFIED STRUCTURAL SUMMARY & ISO TITLE BLOCK
    # ------------------------------------------------------------------
    by0, by1 = 1158, h - 34
    draw.rectangle([36, by0, 1650, by1], fill=PANEL, outline=INK, width=2)
    draw.rectangle([36, by0, 1650, by0 + 32], fill=HDR, outline=INK, width=2)
    draw.text((50, by0 + 6), "VERIFIED STRUCTURAL & MECHANICAL DESIGN MARGINS (NASA GEVS 8.4 g AXIAL / 4.0 g LATERAL, 1 BAR GROUND, 45 K)", fill=INK, font=F_SUB)

    cols_txt = [
        f"Total Unit Mass   : {st.total_mass_kg:.1f} kg (1.50 kg/kWe)\n"
        f"45 K Cold Mass    : {st.cold_mass_45k_kg:.1f} kg\n"
        f"Center of Mass    : z = {st.z_com_m*1000:.1f} mm (offset {st.com_offset_mm:.1f} mm)\n"
        f"Principal MOI     : Ixx={st.ixx_kgm2:.1f}, Izz={st.izz_kgm2:.1f} kg*m2\n"
        f"4-Pt Gimbal Lugs  : Pin {st.gimbal_pin_shear_mpa:.1f} MPa, SF={st.gimbal_min_sf_yield:.1f}x",

        f"Outer Cryostat    : Ti-6Al-4V OD 590 mm, t=5 mm\n"
        f"Launch Buckling   : NASA SP-8007 SF = {st.cryostat_launch_buckling_sf:.1f}x\n"
        f"1-Bar Vacuum Test : Collapse SF = {st.cryostat_1bar_collapse_sf:.1f}x\n"
        f"6x G10-FR4 Struts : OD 28/23 mm, Euler SF = {st.g10_euler_buckling_sf:.1f}x\n"
        f"Cold-Mass Modes   : f_ax={st.g10_freq_axial_hz:.1f} Hz, f_lat={st.g10_freq_lateral_hz:.1f} Hz",

        f"G10 45 K Leak     : {st.g10_heat_leak_45k_w:.2f} W (140 K intercept)\n"
        f"M2-M3 Barrel      : 69.2 kN Lorentz, SP-8007 SF={st.barrel_buckling_sf_nasa:.0f}x\n"
        f"12x M10 Tie-Rods  : {st.tie_rod_preload_kn:.1f} kN cold, SF={st.tie_rod_cold_sf_yield:.2f}x\n"
        f"24x M10 Flanges   : Bolt SF={st.flange_bolt_sf_yield:.2f}x, Seal {st.flange_seal_clamp_margin:.2f}x\n"
        f"0.8 MPa Jacket    : 1.2 MPa Proof SF = {st.jacket_proof_sf:.1f}x",
    ]
    for i, blk in enumerate(cols_txt):
        draw.text((54 + i * 535, by0 + 48), blk, fill=INK, font=F_MONO)

    # ISO Title Block (Bottom-Right)
    draw.rectangle([1668, by0, w - 36, by1], fill=BG, outline=INK, width=2)
    draw.rectangle([1668, by0, w - 36, by0 + 36], fill=INK)
    draw.text((1684, by0 + 8), "SOLOMON-T200-EM  |  OPEN HARDWARE", fill=(255, 255, 255), font=F_HDR)
    draw.text(
        (1684, by0 + 50),
        "PROJECT  : SOLOMON-T36 Open Propulsion\n"
        "UNIT     : SOLOMON-T200-EM (200 kWe TRL 5-9)\n"
        "CAD FILE : cad/t200/exports/solomon_t200_em_full.step\n"
        "BOM FILE : docs/t200/BOM_SOLOMON_T200_EM.csv (22 items)\n"
        "LICENSE  : CERN-OHL-P v2 / CC-BY-SA-4.0 / MIT\n"
        "STATUS   : CI VERIFIED (39 CAD zones, 0 collisions)",
        fill=INK,
        font=F_MONO_B,
    )

    img.save(OUT_S1)
    print(f"Saved Sheet 1: {OUT_S1} ({OUT_S1.stat().st_size / 1024:.1f} KB)")
    return OUT_S1


def generate_sheet2() -> Path:
    """Sheet 2: 4 Zoomed Structural Joint Details & Safety-Factor Chart."""
    st = run_t200_structural_design(verbose=False)
    w, h = 2400, 1500
    img = Image.new("RGB", (w, h), BG)
    draw = ImageDraw.Draw(img)

    draw_frame(
        draw,
        w,
        h,
        "SOL-T200-DWG-002 (SHEET 2/2)",
        "SOLOMON-T200-EM CRITICAL MECHANICAL JOINTS & STRUCTURAL MARGINS",
        "ZOOMED STRUCTURAL DETAILS (A-D)  |  NASA GEVS / SP-8007 / VDI 2230 / ASME  |  CERN-OHL-P v2",
    )

    panels = [
        (36, 98, 1188, 778, "DETAIL A: 45 K BOBBIN FLANGES, 69.2 kN COMPRESSION BARREL & M10 TIE-ROD"),
        (1212, 98, w - 36, 778, "DETAIL B: ISOLATED 2-PHASE ICRH, 24-BAR FARADAY RING & AMB AlN/Si3N4 LINER"),
        (36, 800, 1188, h - 34, "DETAIL C: G10-FR4 V-TRUSS CRYO SUSPENSION & 24-BOLT HELICOFLEX FLANGE"),
        (1212, 800, w - 36, h - 34, "DETAIL D: 4-POINT GIMBAL TRUNNION & VERIFIED STRUCTURAL SAFETY FACTORS"),
    ]
    for x0, y0, x1, y1, title in panels:
        draw.rectangle([x0, y0, x1, y1], fill=PANEL, outline=INK, width=2)
        draw.rectangle([x0, y0, x1, y0 + 36], fill=HDR, outline=INK, width=2)
        draw.text((x0 + 14, y0 + 8), title, fill=INK, font=F_HDR)

    # ------------------------------------------------------------------
    # DETAIL A: 45 K M2-M3 Bobbins + Compression Barrel + Tie-Rod
    # ------------------------------------------------------------------
    ax0, ay0 = 90, 210
    # M2 Bobbin + Winding (left)
    draw.rectangle([ax0, ay0 + 90, ax0 + 280, ay0 + 420], fill=REBCO_COL, outline=INK, width=2)
    draw.rectangle([ax0, ay0 + 420, ax0 + 320, ay0 + 455], fill=TI_COL, outline=INK, width=2)  # Inner sleeve
    draw.rectangle([ax0 + 280, ay0 + 50, ax0 + 320, ay0 + 455], fill=TI_COL, outline=INK, width=2)  # Right flange
    draw.text((ax0 + 45, ay0 + 230), "M2 CHOKE REBCO\n3.06 T (2200 turns)\n45 K, 350 A", fill=(255, 255, 255), font=F_HDR)

    # M3 Bobbin + Winding (right)
    draw.rectangle([ax0 + 510, ay0 + 115, ax0 + 860, ay0 + 390], fill=REBCO_COL, outline=INK, width=2)
    draw.rectangle([ax0 + 470, ay0 + 390, ax0 + 860, ay0 + 425], fill=TI_COL, outline=INK, width=2)
    draw.rectangle([ax0 + 470, ay0 + 50, ax0 + 510, ay0 + 425], fill=TI_COL, outline=INK, width=2)
    draw.text((ax0 + 565, ay0 + 230), "M3 ICRH REBCO\n1.63 T (1280 turns)\n45 K, 350 A", fill=(255, 255, 255), font=F_HDR)

    # 8 mm Inter-Coil Compression Barrel bearing squarely on both flanges
    draw.rectangle([ax0 + 320, ay0 + 62, ax0 + 470, ay0 + 120], fill=TI_DARK, outline=INK, width=2)
    draw.text((ax0 + 332, ay0 + 75), "8 mm Ti BARREL\n69.2 kN", fill=(255, 255, 255), font=F_MONO_B)

    # M10 A286 Tie-Rod spanning across top outside OD
    draw.rectangle([ax0 - 20, ay0 + 12, ax0 + 880, ay0 + 34], fill=(203, 213, 225), outline=INK, width=2)
    draw.rectangle([ax0 + 280, ay0 + 4, ax0 + 320, ay0 + 50], fill=TI_COL, outline=INK, width=2)
    draw.rectangle([ax0 + 470, ay0 + 4, ax0 + 510, ay0 + 50], fill=TI_COL, outline=INK, width=2)
    draw.text((ax0 + 520, ay0 - 22), "12x M10 A286 Tie-Rods (10 kN warm -> 14.5 kN cold preload)", fill=BLUE, font=F_MONO_B)

    # Force arrows showing 69.2 kN attraction resisted by barrel
    draw.line([(ax0 + 250, ay0 + 90), (ax0 + 314, ay0 + 90)], fill=RED, width=4)
    draw.polygon([(ax0 + 318, ay0 + 90), (ax0 + 304, ay0 + 82), (ax0 + 304, ay0 + 98)], fill=RED)
    draw.line([(ax0 + 540, ay0 + 90), (ax0 + 476, ay0 + 90)], fill=RED, width=4)
    draw.polygon([(ax0 + 472, ay0 + 90), (ax0 + 486, ay0 + 82), (ax0 + 486, ay0 + 98)], fill=RED)

    draw.rectangle([ax0, 680, 1140, 756], fill=GREEN_BG, outline=GREEN, width=2)
    draw.text(
        (ax0 + 14, 690),
        f"Full-face flange seating (zero 4 mm lip pinch) | Barrel compressive stress: {st.barrel_lorentz_stress_mpa:.1f} MPa\n"
        f"NASA SP-8007 buckling SF: {st.barrel_buckling_sf_nasa:.0f}x | A286 differential contraction tightens joint at 45 K (SF={st.tie_rod_cold_sf_yield:.2f}x)",
        fill=INK,
        font=F_MONO_B,
    )

    # ------------------------------------------------------------------
    # DETAIL B: Radial Stack at ICRH Zone (AlN -> Si3N4 -> Faraday -> Ph A -> Ph B -> Warm Bore)
    # ------------------------------------------------------------------
    bx0, by0 = 1270, 175
    stack = [
        ("Ti-6Al-4V Stepped Warm Bore (r=110..114 mm)", 42, TI_COL),
        ("0.5 mm Ag-Plated OFHC Cu RF Eddy Shield (r=109.5..110)", 22, GOLD_COL),
        ("Vacuum / RF Gap (6.0 mm radial clearance)", 32, PANEL),
        ("ICRH Phase B Saddle (90/270 deg, r=99..103.5 mm)", 46, CU_B_COL),
        ("Inter-Phase Ceramic/Vacuum Isolation Gap (1.5 mm)", 24, AMBER_BG),
        ("ICRH Phase A Saddle (0/180 deg, r=93..97.5 mm)", 46, CU_A_COL),
        ("24-Bar Floating Mo/W Faraday Shield + AlN Rings (r=89..91.5)", 34, MO_COL),
        ("Bonded Si3N4 0.8 MPa Coolant Jacket + Mo AMB (r=82..88)", 58, SI3N4_COL),
        ("4 mm Sintered AlN Plasma Liner (r=78..82 mm)", 50, ALN_COL),
        ("Argon ICRH Plasma Core (R_p=24.9 mm, 3*r_L gap=+14.8 mm)", 64, (219, 234, 254)),
    ]
    cy = by0
    for lbl, hh, col in stack:
        draw.rectangle([bx0, cy, w - 76, cy + hh], fill=col, outline=INK, width=2 if col != PANEL else 1)
        txt_col = (255, 255, 255) if col in (MO_COL, CU_B_COL, SI3N4_COL) else INK
        draw.text((bx0 + 18, cy + hh // 2 - 7), lbl, fill=txt_col, font=F_MONO_B)
        cy += hh

    draw.rectangle([bx0, 680, w - 76, 756], fill=GREEN_BG, outline=GREEN, width=2)
    draw.text(
        (bx0 + 14, 690),
        f"Zero inter-phase short-circuit (axially & radially isolated Phase A / Phase B) | 1.2 MPa Jacket Proof SF = {st.jacket_proof_sf:.1f}x\n"
        "AMB Ag-Cu-Ti AlN peak temp: 461 K BOL (SF=167x) | 472 K even at -85% neutron saturation (SF=25.0x)",
        fill=INK,
        font=F_MONO_B,
    )

    # ------------------------------------------------------------------
    # DETAIL C: G10-FR4 V-Truss Strut + 24x M10 Helicoflex Vacuum Flange
    # ------------------------------------------------------------------
    cx0, cy0 = 86, 890
    # V-truss struts drawn first, then 140 K shield bar cleanly on top with legible center callout
    draw.line([(cx0 + 245, cy0 + 300), (cx0 + 85, cy0 + 40)], fill=G10_COL, width=18)
    draw.line([(cx0 + 245, cy0 + 300), (cx0 + 405, cy0 + 40)], fill=G10_COL, width=18)
    draw.rectangle([cx0, cy0 + 145, cx0 + 490, cy0 + 167], fill=GOLD_COL, outline=INK, width=1)
    draw.text((cx0 + 108, cy0 + 150), "140 K SHIELD INTERCEPT (THERMAL STRAP)", fill=INK, font=F_SM)
    draw.rectangle([cx0, cy0, cx0 + 490, cy0 + 40], fill=TI_DARK, outline=INK, width=2)
    draw.text((cx0 + 120, cy0 + 12), "300 K OUTER CRYOSTAT SHELL (R=290 mm)", fill=(255, 255, 255), font=F_MONO_B)
    draw.rectangle([cx0, cy0 + 300, cx0 + 490, cy0 + 340], fill=TI_COL, outline=INK, width=2)
    draw.text((cx0 + 90, cy0 + 312), "45 K COLD-MASS MOUNT COLLAR (R=197 mm)", fill=INK, font=F_MONO_B)
    draw.ellipse([cx0 + 231, cy0 + 286, cx0 + 259, cy0 + 314], fill=MO_COL, outline=INK)
    draw.ellipse([cx0 + 71, cy0 + 26, cx0 + 99, cy0 + 54], fill=MO_COL, outline=INK)
    draw.ellipse([cx0 + 391, cy0 + 26, cx0 + 419, cy0 + 54], fill=MO_COL, outline=INK)
    draw.text((cx0 + 12, cy0 + 215), "G10-FR4 Tube\nOD 28 / ID 23\n42 deg V-Truss", fill=GREEN, font=F_MONO_B)

    # Right half: Bolted Vacuum Flange & Helicoflex Seal Joint
    fx0 = cx0 + 540
    draw.rectangle([fx0, cy0 + 30, fx0 + 470, cy0 + 115], fill=TI_COL, outline=INK, width=2)
    draw.text((fx0 + 18, cy0 + 64), "END FLANGE (16 mm Ti-6Al-4V)", fill=INK, font=F_MONO_B)
    draw.rectangle([fx0, cy0 + 115, fx0 + 470, cy0 + 225], fill=TI_DARK, outline=INK, width=2)
    draw.text((fx0 + 18, cy0 + 162), "CRYOSTAT SHELL FLANGE RING", fill=(255, 255, 255), font=F_MONO_B)
    # M10 A286 Bolt passing through
    draw.rectangle([fx0 + 330, cy0 + 5, fx0 + 390, cy0 + 30], fill=MO_COL, outline=INK, width=2)
    draw.rectangle([fx0 + 345, cy0 + 30, fx0 + 375, cy0 + 255], fill=(203, 213, 225), outline=INK, width=2)
    draw.rectangle([fx0 + 330, cy0 + 225, fx0 + 390, cy0 + 255], fill=MO_COL, outline=INK, width=2)
    # Helicoflex metallic O-ring in groove
    draw.ellipse([fx0 + 260, cy0 + 105, fx0 + 286, cy0 + 128], fill=GOLD_COL, outline=RED, width=2)
    draw.text((fx0 + 170, cy0 + 270), "24x M10 A286 Bolts (20 kN preload)\nHelicoflex Metal Seal (1.43x clamp)", fill=INK, font=F_MONO_B)

    draw.rectangle([cx0, h - 122, 1140, h - 52], fill=GREEN_BG, outline=GREEN, width=2)
    draw.text(
        (cx0 + 14, h - 112),
        f"G10 Struts (8.4g/4.0g): sig={st.g10_strut_stress_mpa:.1f} MPa, Euler SF={st.g10_euler_buckling_sf:.1f}x | "
        f"f_ax={st.g10_freq_axial_hz:.1f} Hz, f_lat={st.g10_freq_lateral_hz:.1f} Hz | Q_45K={st.g10_heat_leak_45k_w:.2f} W\n"
        f"Flanges: Bolt SF={st.flange_bolt_sf_yield:.2f}x | 1-Bar Cryostat Collapse SF={st.cryostat_1bar_collapse_sf:.1f}x",
        fill=INK,
        font=F_MONO_B,
    )

    # ------------------------------------------------------------------
    # DETAIL D: Structural Margin Bar Chart (Log Scale SF vs Min Required)
    # ------------------------------------------------------------------
    dx0, dy0, dx1, dy1 = 1520, 880, w - 76, h - 108
    draw.rectangle([dx0, dy0, dx1, dy1], outline=INK, width=2)
    for sf_t in (1, 3, 10, 30, 100, 300):
        tx = dx0 + int((math.log10(sf_t) / math.log10(1100.0)) * (dx1 - dx0))
        draw.line([(tx, dy0), (tx, dy1)], fill=GRID, width=1)
        draw.text((tx - 12, dy1 + 8), f"{sf_t}x", fill=MUTED, font=F_MONO)
    draw.text((dx0 + 200, dy1 + 34), "Verified Structural Safety Factor [log scale]", fill=INK, font=F_SUB)

    sf_rows = [
        ("M2-M3 Barrel SP-8007", st.barrel_buckling_sf_nasa, GREEN),
        ("Cryostat Launch Buckl.", st.cryostat_launch_buckling_sf, GREEN),
        ("4-Pt Gimbal Trunnion", st.gimbal_min_sf_yield, GREEN),
        ("AlN Liner (-85% n Sat)", 25.0, TEAL),
        ("0.8 MPa Jacket Proof", st.jacket_proof_sf, TEAL),
        ("Cryostat 1-Bar Collapse", st.cryostat_1bar_collapse_sf, BLUE),
        ("G10 Struts Euler Buckl.", st.g10_euler_buckling_sf, BLUE),
        ("12x A286 Cold Tie-Rods", st.tie_rod_cold_sf_yield, BLUE),
        ("24x M10 Flange Bolts", st.flange_bolt_sf_yield, BLUE),
    ]
    sy = (dy1 - dy0) // len(sf_rows)
    for idx, (lbl, val, col) in enumerate(sf_rows):
        yc = dy0 + idx * sy + sy // 2
        draw.text((1236, yc - 7), lbl, fill=INK, font=F_MONO_B)
        xe = dx0 + int((math.log10(max(val, 1.0)) / math.log10(1100.0)) * (dx1 - dx0))
        draw.rectangle([dx0 + 2, yc - 14, min(xe, dx1 - 2), yc + 14], fill=col, outline=INK, width=1)
        draw.text((xe + 10, yc - 7), f"{val:.1f}x", fill=INK, font=F_MONO_B)

    img.save(OUT_S2)
    print(f"Saved Sheet 2: {OUT_S2} ({OUT_S2.stat().st_size / 1024:.1f} KB)")
    return OUT_S2


if __name__ == "__main__":
    generate_sheet1()
    generate_sheet2()
