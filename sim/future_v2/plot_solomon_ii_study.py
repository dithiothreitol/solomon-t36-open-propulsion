"""Generate 4-panel technical trade-study dashboard for v2.0 SOLOMON-II conditional fusion study.

Output: docs/assets/solomon_ii_v2_trade_study.png (2200 x 1400 px)
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from sim.future_v2.solver_solomon_ii_fusion import (  # noqa: E402
    compute_fusion_gain_curve,
    run_solomon_ii_study,
)

OUT_PATH = ROOT / "docs" / "assets" / "solomon_ii_v2_trade_study.png"

BG = (248, 250, 252)
PANEL = (255, 255, 255)
HDR = (226, 235, 248)
INK = (15, 23, 42)
MUTED = (71, 85, 105)
GRID = (226, 232, 240)
BLUE = (29, 78, 216)
TEAL = (15, 118, 110)
AMBER = (217, 119, 6)
RED = (185, 28, 28)
SLATE = (100, 116, 139)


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


F_BANNER = _font(25, bold=True)
F_SUB = _font(15, bold=False)
F_HDR = _font(17, bold=True)
F_BODY = _font(14, bold=False)
F_BODY_B = _font(14, bold=True)
F_MONO = _font(13, bold=False, mono=True)
F_MONO_B = _font(13, bold=True, mono=True)


def draw_panel_box(draw: ImageDraw.ImageDraw, x0: int, y0: int, x1: int, y1: int, title: str) -> None:
    draw.rectangle([x0, y0, x1, y1], fill=PANEL, outline=INK, width=2)
    draw.rectangle([x0, y0, x1, y0 + 38], fill=HDR, outline=INK, width=2)
    draw.text((x0 + 14, y0 + 8), title, fill=INK, font=F_HDR)


def main() -> None:
    res = run_solomon_ii_study(verbose=False)

    w, h = 2200, 1400
    img = Image.new("RGB", (w, h), BG)
    draw = ImageDraw.Draw(img)

    # Outer border & title banner
    draw.rectangle([18, 18, w - 18, h - 18], outline=INK, width=3)
    draw.rectangle([34, 34, w - 34, 108], fill=HDR, outline=INK, width=2)
    draw.text(
        (52, 44),
        "SOLOMON-II (v2.0) CONDITIONAL FUSION CORE UPGRADE STUDY  |  QUANTITATIVE ENTRY GATES vs LOCKED 2026 FISSION BASELINE",
        fill=INK,
        font=F_BANNER,
    )
    draw.text(
        (52, 78),
        "Locked 2026 Flight Baseline: SOLOMON-15 (15 MWe HALEU P54 + 4+1 SOLOMON-T36, LAr, 364 d)  |  Fusion Upgrade Conditional on Terrestrial Q_eng > 1 Demonstration",
        fill=MUTED,
        font=F_SUB,
    )

    # 4-panel grid coordinates
    # Top row: y=126..740 | Bottom row: y=758..1366
    # Left col: x=34..1090 | Right col: x=1110..2166
    # =========================================================================
    # PANEL A (Top-Left): Waste Heat per MWe vs Engineering Net Gain Q_eng
    # =========================================================================
    ax0, ay0, ax1, ay1 = 34, 126, 1090, 740
    draw_panel_box(draw, ax0, ay0, ax1, ay1, "A. ENGINEERING NET GAIN (Q_eng) vs RADIATOR WASTE HEAT PENALTY")

    gx0, gy0, gx1, gy1 = ax0 + 95, ay0 + 70, ax1 - 36, ay1 - 74
    draw.rectangle([gx0, gy0, gx1, gy1], fill=(248, 250, 252), outline=INK, width=2)

    # Axes: Q_eng in [1.0, 6.0], Waste [MWth/MWe] in [0, 8.0]
    for y_val in range(0, 9, 2):
        yp = gy1 - (y_val / 8.0) * (gy1 - gy0)
        draw.line([gx0, yp, gx1, yp], fill=GRID, width=1)
        draw.text((gx0 - 38, yp - 7), f"{y_val:.0f}", fill=MUTED, font=F_MONO)
    for x_val in [1.0, 2.0, 3.0, 4.0, 5.0, 6.0]:
        xp = gx0 + ((x_val - 1.0) / 5.0) * (gx1 - gx0)
        draw.line([xp, gy0, xp, gy1], fill=GRID, width=1)
        draw.text((xp - 12, gy1 + 8), f"{x_val:.0f}", fill=MUTED, font=F_MONO)
    draw.text((gx0 - 82, gy0 - 24), "Waste [MWth/MWe]", fill=INK, font=F_MONO_B)
    draw.text((0.5 * (gx0 + gx1) - 115, gy1 + 34), "Engineering Gain Q_eng = P_gross / P_driver", fill=INK, font=F_MONO_B)

    # Horizontal dashed reference: Locked 2026 SOLOMON-P54 28% Brayton fission (2.57 MWth/MWe)
    y_fis = gy1 - (2.571 / 8.0) * (gy1 - gy0)
    for sx in range(gx0, gx1, 18):
        draw.line([sx, y_fis, min(sx + 10, gx1), y_fis], fill=SLATE, width=2)
    draw.text((gx1 - 415, y_fis - 20), "Locked 2026 Fission P54 (28% Brayton: 2.57 MWth/MWe)", fill=SLATE, font=F_MONO_B)

    # Vertical dashed line: Practical Propulsion Gate Q_eng = 3.0
    x_q3 = gx0 + ((3.0 - 1.0) / 5.0) * (gx1 - gx0)
    for sy in range(gy0, gy1, 16):
        draw.line([x_q3, sy, x_q3, min(sy + 9, gy1)], fill=RED, width=2)
    draw.text((x_q3 + 8, gy0 + 12), "Practical Propulsion Gate: Q_eng >= 3.0", fill=RED, font=F_MONO_B)

    q_sci_arr = np.linspace(1.2, 18.0, 400)
    curves = [
        ("D-3He Pulsed FRC (Inductive DEC)", 0.75, 0.25, 0.70, 0.32, 0.80, 1.00, TEAL, res.gain_cases[0]),
        ("D-3He Direct Fusion Drive (SOL+DEC)", 0.70, 0.30, 0.65, 0.30, 0.75, 1.00, BLUE, res.gain_cases[1]),
        ("D-T Pulsed FRC (Thermal Blanket)", 0.18, 0.82, 0.65, 0.35, 0.80, 1.12, AMBER, res.gain_cases[2]),
    ]
    for _lbl, f_d, f_t, e_d, e_t, e_dr, bm, col, g_pt in curves:
        qe, wm = compute_fusion_gain_curve(q_sci_arr, f_d, f_t, e_d, e_t, e_dr, bm)
        mask = np.isfinite(wm) & (qe >= 1.08) & (qe <= 6.0) & (wm <= 8.0)
        pts = [
            (gx0 + ((float(xv) - 1.0) / 5.0) * (gx1 - gx0), gy1 - (float(yv) / 8.0) * (gy1 - gy0))
            for xv, yv in zip(qe[mask], wm[mask], strict=True)
        ]
        if len(pts) >= 2:
            draw.line(pts, fill=col, width=3)
        # Design point marker
        dx = gx0 + ((g_pt.q_eng_design - 1.0) / 5.0) * (gx1 - gx0)
        dy = gy1 - (g_pt.waste_mwth_per_mwe / 8.0) * (gy1 - gy0)
        draw.ellipse([dx - 6, dy - 6, dx + 6, dy + 6], fill=col, outline=INK, width=2)

    # Clean legend box in top-right of Panel A
    lx0, ly0 = gx1 - 460, gy0 + 42
    draw.rectangle([lx0, ly0, gx1 - 14, ly0 + 112], fill=PANEL, outline=INK, width=1)
    for idx, (lbl, *_rest, col, g_pt) in enumerate(curves):
        ly = ly0 + 12 + idx * 32
        draw.line([lx0 + 12, ly + 8, lx0 + 40, ly + 8], fill=col, width=4)
        draw.ellipse([lx0 + 21, ly + 3, lx0 + 31, ly + 13], fill=col, outline=INK)
        draw.text(
            (lx0 + 48, ly),
            f"{lbl} ({g_pt.waste_mwth_per_mwe:.2f} @ Q={g_pt.q_eng_design:.1f})",
            fill=INK,
            font=F_MONO,
        )

    # =========================================================================
    # PANEL B (Top-Right): 40 K HTS REBCO Neutron Shield Mass Comparison
    # =========================================================================
    bx0, by0, bx1, by1 = 1110, 126, 2166, 740
    draw_panel_box(draw, bx0, by0, bx1, by1, "B. 40 K HTS REBCO COIL NEUTRON SHIELDING (W/B4C/LiH, 2.0 FPY & < 10 W)")

    # Key finding callout cleanly above plot area (zero overlap with bars)
    draw.rectangle([bx0 + 22, by0 + 48, bx1 - 22, by0 + 82], fill=(236, 253, 245), outline=TEAL, width=2)
    draw.text(
        (bx0 + 36, by0 + 57),
        "Key Finding: Separating Pulsed D-3He FRC from Aft SOLOMON-T36 Cuts 40 K HTS Shield Mass by 47 t to 157 t",
        fill=TEAL,
        font=F_MONO_B,
    )

    bgx0, bgy0, bgx1, bgy1 = bx0 + 305, by0 + 98, bx1 - 55, by1 - 78
    draw.rectangle([bgx0, bgy0, bgx1, bgy1], fill=(248, 250, 252), outline=INK, width=2)

    max_m = 200.0
    for m_tick in range(0, 201, 40):
        xp = bgx0 + (m_tick / max_m) * (bgx1 - bgx0)
        draw.line([xp, bgy0, xp, bgy1], fill=GRID, width=1)
        draw.text((xp - 14, bgy1 + 8), f"{m_tick}", fill=MUTED, font=F_MONO)
    draw.text((0.5 * (bgx0 + bgx1) - 135, bgy1 + 36), "Required W/B4C/LiH Shield Mass [metric tons]", fill=INK, font=F_MONO_B)

    bar_colors = [TEAL, BLUE, AMBER, RED]
    short_labels = [
        "D-3He FRC 15 MWe\n(Aft T36 Shadow, 5m)",
        "D-3He FRC 30 MWe\n(Aft T36 Shadow, 5m)",
        "D-3He DFD 30 MWe\n(In-Bore 4pi HTS)",
        "D-T FRC 30 MWe\n(In-Bore 4pi HTS)",
    ]
    n_bars = len(res.shield_cases)
    slot_h = (bgy1 - bgy0) / n_bars
    for i, (sc, lbl, col) in enumerate(zip(res.shield_cases, short_labels, bar_colors, strict=True)):
        yc = bgy0 + (i + 0.5) * slot_h
        bh = 44
        bw = (sc.shield_mass_t / max_m) * (bgx1 - bgx0)
        draw.rectangle([bgx0, yc - bh / 2, bgx0 + bw, yc + bh / 2], fill=col, outline=INK, width=2)
        lines = lbl.split("\n")
        draw.text((bx0 + 18, yc - 18), lines[0], fill=INK, font=F_BODY_B)
        draw.text((bx0 + 18, yc + 2), lines[1], fill=MUTED, font=F_MONO)
        val_txt = f"{sc.shield_mass_t:.1f} t  ({sc.shield_thickness_m*100:.0f} cm, {sc.cryo_40k_nuc_heat_w:.1f} W @ 40 K)"
        tx = bgx0 + bw + 10
        if tx + 270 > bgx1:
            tx = bgx0 + bw - 285
            draw.text((tx, yc - 8), val_txt, fill=(255, 255, 255), font=F_MONO_B)
        else:
            draw.text((tx, yc - 8), val_txt, fill=INK, font=F_MONO_B)

    # =========================================================================
    # PANEL C (Bottom-Left): Mars-Only LAr Round-Trip Mission Comparison (DOP853)
    # =========================================================================
    cx0, cy0, cx1, cy1 = 34, 758, 1090, 1366
    draw_panel_box(draw, cx0, cy0, cx1, cy1, "C. MARS-ONLY LIQUID ARGON ROUND-TRIP PERFORMANCE (DOP853, 40-DAY HEMO STAY)")

    cgx0, cgy0, cgx1, cgy1 = cx0 + 82, cy0 + 86, cx1 - 40, cy1 - 120
    draw.rectangle([cgx0, cgy0, cgx1, cgy1], fill=(248, 250, 252), outline=INK, width=2)

    for d_tick in range(0, 401, 100):
        yp = cgy1 - (d_tick / 400.0) * (cgy1 - cgy0)
        draw.line([cgx0, yp, cgx1, yp], fill=GRID, width=1)
        draw.text((cgx0 - 46, yp - 7), f"{d_tick:3d}", fill=MUTED, font=F_MONO)
    draw.text((cgx0 - 66, cgy0 - 26), "Mission Days", fill=INK, font=F_MONO_B)

    tier_cols = [SLATE, TEAL, BLUE]
    group_w = (cgx1 - cgx0) / len(res.tiers)
    for idx, (t, col) in enumerate(zip(res.tiers, tier_cols, strict=True)):
        xc = cgx0 + (idx + 0.5) * group_w
        bw = 115
        # Stacked bar: Outbound + 40d Mars HEMO Stay + Return
        h_out = (t.outbound_days / 400.0) * (cgy1 - cgy0)
        h_stay = (t.stay_days / 400.0) * (cgy1 - cgy0)
        h_ret = (t.return_days / 400.0) * (cgy1 - cgy0)
        y_b = cgy1
        draw.rectangle([xc - bw / 2, y_b - h_out, xc + bw / 2, y_b], fill=col, outline=INK, width=2)
        draw.rectangle([xc - bw / 2, y_b - h_out - h_stay, xc + bw / 2, y_b - h_out], fill=AMBER, outline=INK, width=2)
        light_col = tuple(min(255, c + 65) for c in col)
        draw.rectangle(
            [xc - bw / 2, y_b - h_out - h_stay - h_ret, xc + bw / 2, y_b - h_out - h_stay],
            fill=light_col,
            outline=INK,
            width=2,
        )
        # Segment labels inside bar
        draw.text((xc - 24, y_b - h_out / 2 - 7), f"{t.outbound_days}d", fill=(255, 255, 255), font=F_MONO_B)
        draw.text((xc - 18, y_b - h_out - h_stay / 2 - 7), "40d", fill=INK, font=F_MONO_B)
        draw.text((xc - 24, y_b - h_out - h_stay - h_ret / 2 - 7), f"{t.return_days}d", fill=INK, font=F_MONO_B)

        # Total label above bar
        y_top = y_b - h_out - h_stay - h_ret
        top_lbl = f"{t.total_days} DAYS"
        tw = draw.textbbox((0, 0), top_lbl, font=F_HDR)[2]
        draw.text((xc - tw / 2, y_top - 28), top_lbl, fill=INK, font=F_HDR)

        # Detailed caption under axis
        cap1 = t.tier_id
        cap2 = f"{t.p_net_mwe:.0f} MWe ({t.active_t36_units}+{t.spare_t36_units} T36) | alpha={t.alpha_sys_kg_kwe:.2f}"
        cap3 = f"Dry {t.dry_mass_t:.0f}t | HEEO {t.m0_heeo_t:.0f}t | Res +{t.reserve_argon_t:.1f}t"
        cap4 = f"Radiators: {t.rad_total_m2:.0f} m2"
        for k, line in enumerate([cap1, cap2, cap3, cap4]):
            f_use = F_BODY_B if k == 0 else F_MONO
            lw = draw.textbbox((0, 0), line, font=f_use)[2]
            draw.text((xc - lw / 2, cgy1 + 10 + k * 21), line, fill=INK if k == 0 else MUTED, font=f_use)

    # Mini stack legend in top-right of Panel C
    draw.rectangle([cgx1 - 240, cgy0 + 10, cgx1 - 10, cgy0 + 82], fill=PANEL, outline=INK, width=1)
    draw.rectangle([cgx1 - 228, cgy0 + 18, cgx1 - 210, cgy0 + 32], fill=BLUE, outline=INK)
    draw.text((cgx1 - 202, cgy0 + 17), "Outbound (4500/5000 s)", fill=INK, font=F_MONO)
    draw.rectangle([cgx1 - 228, cgy0 + 39, cgx1 - 210, cgy0 + 53], fill=AMBER, outline=INK)
    draw.text((cgx1 - 202, cgy0 + 38), "Mars 1-Sol HEMO (40 d)", fill=INK, font=F_MONO)
    draw.rectangle([cgx1 - 228, cgy0 + 60, cgx1 - 210, cgy0 + 74], fill=(165, 195, 250), outline=INK)
    draw.text((cgx1 - 202, cgy0 + 59), "Return Leg (5000 s)", fill=INK, font=F_MONO)

    # =========================================================================
    # PANEL D (Bottom-Right): Modular Drop-In Bus & Terrestrial TRL Entry Gates
    # =========================================================================
    dx0, dy0, dx1, dy1 = 1110, 758, 2166, 1366
    draw_panel_box(draw, dx0, dy0, dx1, dy1, "D. MODULAR DROP-IN INTERFACE (IF-01 10 kV DC) & TERRESTRIAL ENTRY GATES")

    # Top half of Panel D: Clean schematic showing drop-in replacement on IF-01 10 kV DC Bus
    sy0 = dy0 + 54
    # Left boxes (Power Core options)
    draw.rectangle([dx0 + 24, sy0, dx0 + 340, sy0 + 76], fill=(241, 245, 249), outline=SLATE, width=2)
    draw.text((dx0 + 36, sy0 + 10), "2026 LOCKED: SOLOMON-P54", fill=INK, font=F_BODY_B)
    draw.text((dx0 + 36, sy0 + 32), "53.6 MWth HALEU + He-Xe Brayton", fill=MUTED, font=F_MONO)
    draw.text((dx0 + 36, sy0 + 50), "15 MWe | alpha=6.34 | TRL 5-6", fill=SLATE, font=F_MONO_B)

    draw.rectangle([dx0 + 24, sy0 + 96, dx0 + 340, sy0 + 172], fill=(236, 253, 245), outline=TEAL, width=2)
    draw.text((dx0 + 36, sy0 + 106), "FUTURE v2.0: D-3He PULSED FRC", fill=TEAL, font=F_BODY_B)
    draw.text((dx0 + 36, sy0 + 128), "Inductive DEC + Shadow Shield", fill=MUTED, font=F_MONO)
    draw.text((dx0 + 36, sy0 + 146), "15-30 MWe | Q_eng>3 | TRL 2-3", fill=TEAL, font=F_MONO_B)

    # Center Bus box (IF-01 10 kV DC)
    draw.rectangle([dx0 + 400, sy0 + 24, dx0 + 620, sy0 + 148], fill=(239, 246, 255), outline=BLUE, width=3)
    draw.text((dx0 + 422, sy0 + 42), "LOCKED CDR BUS", fill=BLUE, font=F_HDR)
    draw.text((dx0 + 422, sy0 + 70), "IF-01: 10 kV DC", fill=INK, font=F_MONO_B)
    draw.text((dx0 + 422, sy0 + 92), "IF-05: 5 m Boom", fill=INK, font=F_MONO)
    draw.text((dx0 + 422, sy0 + 112), "Shadow Shielded", fill=MUTED, font=F_MONO)

    # Arrows into Bus
    draw.line([dx0 + 340, sy0 + 38, dx0 + 400, sy0 + 68], fill=SLATE, width=3)
    draw.line([dx0 + 340, sy0 + 134, dx0 + 400, sy0 + 106], fill=TEAL, width=3)

    # Right box (Retained SOLOMON-T36 Cluster)
    draw.rectangle([dx0 + 680, sy0 + 10, dx1 - 24, sy0 + 162], fill=(254, 243, 199), outline=AMBER, width=2)
    draw.text((dx0 + 694, sy0 + 22), "RETAINED CDR v1.0 PROPULSION", fill=INK, font=F_BODY_B)
    draw.text((dx0 + 694, sy0 + 48), "SOLOMON-T36 (3.625 MWe/unit)", fill=INK, font=F_MONO_B)
    draw.text((dx0 + 694, sy0 + 70), "4+1 (15 MWe) or 8+2 (30 MWe)", fill=MUTED, font=F_MONO)
    draw.text((dx0 + 694, sy0 + 92), "40 K HTS REBCO Nozzle (1.98)", fill=MUTED, font=F_MONO)
    draw.text((dx0 + 694, sy0 + 114), "2.5 MPa He AlN + SiC PPU", fill=MUTED, font=F_MONO)
    draw.text((dx0 + 694, sy0 + 136), "Liquid Argon (3000-5000 s)", fill=TEAL, font=F_MONO_B)
    draw.line([dx0 + 620, sy0 + 86, dx0 + 680, sy0 + 86], fill=BLUE, width=4)

    # Bottom half of Panel D: Mandatory Terrestrial Entry Gates Table
    tx0, ty0, tx1, ty1 = dx0 + 24, sy0 + 190, dx1 - 24, dy1 - 18
    draw.rectangle([tx0, ty0, tx1, ty1], fill=PANEL, outline=INK, width=2)
    draw.rectangle([tx0, ty0, tx1, ty0 + 30], fill=HDR, outline=INK, width=1)
    draw.text((tx0 + 10, ty0 + 6), "MANDATORY TERRESTRIAL DEMO GATES BEFORE SOLOMON-II CAN ENTER PDR", fill=INK, font=F_MONO_B)

    gate_rows = [
        ("GATE G1: Engineering Net Gain", "Sustained Q_eng >= 3.0 (Q_sci >= 5.0 D-3He FRC)", "NOT MET (TRL 2-3)"),
        ("GATE G2: Direct EM Conversion", "Inductive DEC efficiency >= 65% at 10 kV DC", "NOT MET (TRL 3)"),
        ("GATE G3: Core Specific Mass", "Core + DEC + Shield + Rad alpha < 4.5 kg/kWe", "NOT MET (TRL 2)"),
        ("GATE G4: Pulsed Rep-Rate Life", "10^8+ shots (> 1000 h) zero electrode erosion", "NOT MET (TRL 3)"),
        ("GATE G5: 3He Fuel Supply", "Multi-kg 3He sourcing or D-D catalyzed breeding", "NOT MET (TRL 2)"),
        ("GATE G6: REBCO Neutron Shield", "Shadow shield <= 20 t holding 40 K heat < 10 W", "ANALYTIC PASS"),
    ]
    row_h = (ty1 - (ty0 + 30)) // len(gate_rows)
    for idx, (gname, gspec, gstat) in enumerate(gate_rows):
        ry = ty0 + 30 + idx * row_h
        if idx % 2 == 1:
            draw.rectangle([tx0 + 1, ry, tx1 - 1, ry + row_h], fill=(248, 250, 252))
        draw.line([tx0, ry, tx1, ry], fill=GRID, width=1)
        draw.text((tx0 + 10, ry + 11), gname, fill=INK, font=F_MONO_B)
        draw.text((tx0 + 295, ry + 11), gspec, fill=MUTED, font=F_MONO)
        stat_col = TEAL if "PASS" in gstat else RED
        draw.text((tx1 - 170, ry + 11), gstat, fill=stat_col, font=F_MONO_B)

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    img.save(OUT_PATH, optimize=True)
    print(f"Generated: {OUT_PATH} ({OUT_PATH.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
