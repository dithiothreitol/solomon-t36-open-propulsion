"""Generate 4-panel v1.3 V&V Literature Benchmark & NEP Neutron Degradation Dashboard.

Output: docs/assets/solomon_v13_vv_and_radiation.png (2200 x 1400 px)
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
for _p in (ROOT / "sim" / "validation", ROOT / "sim" / "multiphysics", ROOT / "sim" / "python"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from benchmark_vx200_hdlt import (  # noqa: E402
    evaluate_stage1_rf_point,
    run_vv_literature_benchmark,
)
from cht_he_aln.solver_aln_neutron_degradation import (  # noqa: E402
    ALPHA_ALN,
    E_ALN_PA,
    LIMIT_ALN_STRUCT_NM2,
    LIMIT_REBCO_COIL_NM2,
    LIMIT_SIC_PPU_NM2,
    NU_ALN,
    Q_PEAK_WM2,
    SIGMA_FLEX_MPA,
    T_WALL_M,
    aln_k_irradiated,
    run_aln_neutron_audit,
)

OUT_PATH = ROOT / "docs" / "assets" / "solomon_v13_vv_and_radiation.png"

BG = (248, 250, 252)
PANEL = (255, 255, 255)
HDR = (226, 235, 248)
INK = (15, 23, 42)
MUTED = (71, 85, 105)
GRID = (226, 232, 240)
BLUE = (29, 78, 216)
TEAL = (15, 118, 110)
GREEN = (21, 128, 61)
AMBER = (217, 119, 6)
AMBER_FILL = (254, 243, 199)
RED = (185, 28, 28)
PURPLE = (126, 34, 206)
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
F_LABEL = _font(14, bold=True)
F_MONO = _font(13, bold=False, mono=True)
F_MONO_B = _font(13, bold=True, mono=True)


def draw_panel(draw: ImageDraw.ImageDraw, x0: int, y0: int, x1: int, y1: int, title: str) -> None:
    draw.rectangle([x0, y0, x1, y1], fill=PANEL, outline=INK, width=2)
    draw.rectangle([x0, y0, x1, y0 + 38], fill=HDR, outline=INK, width=2)
    draw.text((x0 + 14, y0 + 8), title, fill=INK, font=F_HDR)


def draw_dashed_hline(
    draw: ImageDraw.ImageDraw, x0: int, x1: int, y: int, color: tuple[int, int, int], width: int = 2
) -> None:
    for x in range(x0, x1, 16):
        draw.line([(x, y), (min(x + 9, x1), y)], fill=color, width=width)


def draw_dashed_vline(
    draw: ImageDraw.ImageDraw, x: int, y0: int, y1: int, color: tuple[int, int, int], width: int = 2
) -> None:
    for y in range(y0, y1, 14):
        draw.line([(x, y), (x, min(y + 8, y1))], fill=color, width=width)


def generate_v13_dashboard() -> Path:
    """Create 4-panel technical V&V and neutron-durability summary dashboard."""
    vv = run_vv_literature_benchmark(verbose=False)
    rad = run_aln_neutron_audit(verbose=False)

    w, h = 2200, 1400
    img = Image.new("RGB", (w, h), BG)
    draw = ImageDraw.Draw(img)

    # Top Banner
    draw.rectangle([24, 18, w - 24, 92], fill=INK)
    draw.text(
        (44, 28),
        "SOLOMON-T36 v1.3: EXPERIMENTAL LITERATURE V&V BENCHMARK & 25,000-HOUR NEP NEUTRON DURABILITY",
        fill=(255, 255, 255),
        font=F_BANNER,
    )
    draw.text(
        (44, 62),
        "Unmodified SOLOMON models vs Ad Astra VX-200 & Takahashi Helicon data  |  Snead (2005) / Yano AlN neutron degradation & SiC PPU shielding",
        fill=(203, 213, 225),
        font=F_SUB,
    )

    # ------------------------------------------------------------------
    # PANEL 1 (Top-Left): VX-200 Experimental Curve vs Unmodified Stage 1
    # ------------------------------------------------------------------
    p1 = (24, 108, 1088, 728)
    draw_panel(draw, *p1, "1. Blind V&V: Unmodified Stage 1 RF-to-Jet Efficiency vs VX-200 Argon Data")
    ax0, ay0, ax1, ay1 = p1[0] + 82, p1[1] + 64, p1[2] - 32, p1[3] - 68

    def map1(isp: float, eta: float) -> tuple[int, int]:
        px = ax0 + int((isp - 1000.0) / 4800.0 * (ax1 - ax0))
        py = ay1 - int((eta - 20.0) / 75.0 * (ay1 - ay0))
        return px, py

    for isp_tick in (1500, 2500, 3500, 4500, 5500):
        tx, _ = map1(float(isp_tick), 20.0)
        draw.line([(tx, ay0), (tx, ay1)], fill=GRID, width=1)
        draw.text((tx - 18, ay1 + 8), f"{isp_tick}", fill=MUTED, font=F_MONO)
    for eta_tick in (30, 45, 60, 75, 90):
        _, ty = map1(1000.0, float(eta_tick))
        draw.line([(ax0, ty), (ax1, ty)], fill=GRID, width=1)
        draw.text((ax0 - 44, ty - 7), f"{eta_tick}%", fill=MUTED, font=F_MONO)
    draw.rectangle([ax0, ay0, ax1, ay1], outline=INK, width=2)
    draw.text((ax0 + 360, ay1 + 34), "Specific Impulse, Isp [s]", fill=INK, font=F_LABEL)
    draw.text((p1[0] + 12, ay0 + 8), "eta_RF\n[%]", fill=INK, font=F_MONO_B)

    # Unmodified Stage 1 curve
    isp_sweep = np.linspace(1200.0, 5600.0, 110)
    pts1 = [map1(float(v), evaluate_stage1_rf_point(float(v), 200.0e3)[0] * 100.0) for v in isp_sweep]
    draw.line(pts1, fill=BLUE, width=4)

    # Locked SOLOMON-T36 points (3000, 4500, 5000 s)
    for isp_sol in (3000.0, 4500.0, 5000.0):
        eta_sol = evaluate_stage1_rf_point(isp_sol, 3.335e6)[0] * 100.0
        sx, sy = map1(isp_sol, eta_sol)
        draw.polygon([(sx, sy - 8), (sx + 8, sy), (sx, sy + 8), (sx - 8, sy)], fill=GREEN, outline=INK)

    # VX-200 measured points with error bars (Longmier et al. 2011)
    vx_points = [
        (1660.0, 41.5, 120.0, 5.2, f"VX-200 1660 s: 51 mN/kW (41.5%)\nPred: {vv.vx200_low_isp_tp_pred_mn_kw:.1f} mN/kW (+9.9% CEX gap)", (1920.0, 32.0)),
        (4900.0, 72.0, 300.0, 9.0, f"VX-200 4900 +/- 300 s: 72 +/- 9%\nPred: {vv.vx200_high_isp_eta_pred_pct:.1f}% (0.27 sigma, PASS)", (2450.0, 88.0)),
    ]
    for isp_v, eta_v, ex, ey, note, box_pos in vx_points:
        cx, cy = map1(isp_v, eta_v)
        lx, _ = map1(isp_v - ex, eta_v)
        rx, _ = map1(isp_v + ex, eta_v)
        _, uy = map1(isp_v, eta_v + ey)
        _, dy = map1(isp_v, eta_v - ey)
        draw.line([(lx, cy), (rx, cy)], fill=AMBER, width=3)
        draw.line([(cx, uy), (cx, dy)], fill=AMBER, width=3)
        draw.line([(cx - 6, uy), (cx + 6, uy)], fill=AMBER, width=3)
        draw.line([(cx - 6, dy), (cx + 6, dy)], fill=AMBER, width=3)
        draw.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=AMBER, outline=INK, width=2)

        bx, by = map1(*box_pos)
        draw.rectangle([bx, by, bx + 335, by + 44], fill=AMBER_FILL, outline=AMBER, width=2)
        draw.text((bx + 8, by + 6), note, fill=INK, font=F_MONO)
        draw.line([(bx + 335 if bx < cx else bx, by + 22), (cx, cy)], fill=AMBER, width=2)

    # Legend box Panel 1
    leg1 = (ax1 - 360, ay1 - 86, ax1 - 12, ay1 - 12)
    draw.rectangle(leg1, fill=BG, outline=SLATE, width=1)
    draw.line([(leg1[0] + 12, leg1[1] + 16), (leg1[0] + 42, leg1[1] + 16)], fill=BLUE, width=4)
    draw.text((leg1[0] + 50, leg1[1] + 9), "Unmodified Stage 1 RF-to-jet", fill=INK, font=F_MONO)
    draw.ellipse([leg1[0] + 21, leg1[1] + 34, leg1[0] + 33, leg1[1] + 46], fill=AMBER, outline=INK)
    draw.text((leg1[0] + 50, leg1[1] + 33), "VX-200 Ar (Longmier 2011)", fill=INK, font=F_MONO)
    draw.polygon([(leg1[0] + 27, leg1[1] + 54), (leg1[0] + 34, leg1[1] + 61), (leg1[0] + 27, leg1[1] + 68), (leg1[0] + 20, leg1[1] + 61)], fill=GREEN, outline=INK)
    draw.text((leg1[0] + 50, leg1[1] + 55), "SOLOMON-T36 (3000/4500/5000 s)", fill=INK, font=F_MONO)

    # ------------------------------------------------------------------
    # PANEL 2 (Top-Right): Subsystem Predictions vs Published Bands
    # ------------------------------------------------------------------
    p2 = (1112, 108, w - 24, 728)
    draw_panel(draw, *p2, "2. Subsystem V&V: Conservative Baseline & 2D ROM vs Published Bands")
    bx0, by0, bx1, by1 = p2[0] + 210, p2[1] + 68, p2[2] - 42, p2[3] - 112

    for pct in (0, 20, 40, 60, 80, 100):
        tx = bx0 + int(pct / 105.0 * (bx1 - bx0))
        draw.line([(tx, by0), (tx, by1)], fill=GRID, width=1)
        draw.text((tx - 14, by1 + 6), f"{pct}%", fill=MUTED, font=F_MONO)
    draw.rectangle([bx0, by0, bx1, by1], outline=INK, width=2)
    draw.text((bx0 + 320, by1 + 28), "Efficiency [%]", fill=INK, font=F_LABEL)

    rows = [
        ("Magnetic Nozzle\nDivergence", 93.0, 96.0, 92.0, vv.nozzle_eta_2d_pct, "Exp 93-96% | Stage1: 92% | 2D: 95.3%"),
        ("ICRH RF\nCoupling", 85.0, 89.0, 88.0, vv.icrh_eta_stix_2d_pct, "Exp 85-89% | Stage1: 88% | Stix 2D: 94.9%"),
        ("VX-200 4900 s\nRF Efficiency", 63.0, 81.0, vv.vx200_high_isp_eta_pred_pct, None, f"Exp 72+/-9% | Blind Pred: {vv.vx200_high_isp_eta_pred_pct:.1f}%"),
        ("3 kW Ar Helicon\n(Takahashi Band)", 6.0, 20.0, vv.lab_3kw_eta_pct, None, f"Exp 6-20% | Lab 3kW: {vv.lab_3kw_eta_pct:.1f}% (12 mN/kW)"),
    ]
    step_y = (by1 - by0) // len(rows)
    for idx, (lbl, lo, hi, v_lock, v_2d, desc) in enumerate(rows):
        yc = by0 + idx * step_y + step_y // 2
        draw.text((p2[0] + 18, yc - 18), lbl, fill=INK, font=F_LABEL)
        x_lo = bx0 + int(lo / 105.0 * (bx1 - bx0))
        x_hi = bx0 + int(hi / 105.0 * (bx1 - bx0))
        draw.rectangle([x_lo, yc - 18, x_hi, yc + 18], fill=AMBER_FILL, outline=AMBER, width=2)
        # Locked baseline diamond
        xl = bx0 + int(v_lock / 105.0 * (bx1 - bx0))
        draw.polygon([(xl, yc - 10), (xl + 10, yc), (xl, yc + 10), (xl - 10, yc)], fill=GREEN, outline=INK)
        # Optional 2D ROM triangle
        if v_2d is not None:
            x2 = bx0 + int(v_2d / 105.0 * (bx1 - bx0))
            draw.polygon([(x2, yc - 11), (x2 + 10, yc + 9), (x2 - 10, yc + 9)], fill=BLUE, outline=INK)
        # Clean annotation below bar, always inside axis
        draw.text((bx0 + 12, yc + 23), desc, fill=MUTED, font=F_MONO_B)

    # Legend Panel 2
    ly2 = p2[3] - 42
    draw.rectangle([p2[0] + 24, ly2 - 6, p2[2] - 24, ly2 + 26], fill=BG, outline=SLATE, width=1)
    draw.rectangle([p2[0] + 40, ly2 + 2, p2[0] + 64, ly2 + 18], fill=AMBER_FILL, outline=AMBER, width=2)
    draw.text((p2[0] + 72, ly2 + 2), "Published Experimental Band", fill=INK, font=F_MONO)
    draw.polygon([(p2[0] + 340, ly2 + 2), (p2[0] + 349, ly2 + 10), (p2[0] + 340, ly2 + 18), (p2[0] + 331, ly2 + 10)], fill=GREEN, outline=INK)
    draw.text((p2[0] + 358, ly2 + 2), "SOLOMON Locked Baseline / Lab", fill=INK, font=F_MONO)
    draw.polygon([(p2[0] + 668, ly2 + 2), (p2[0] + 677, ly2 + 18), (p2[0] + 659, ly2 + 18)], fill=BLUE, outline=INK)
    draw.text((p2[0] + 686, ly2 + 2), "2D Multiphysics ROM (v1.2)", fill=INK, font=F_MONO)

    # ------------------------------------------------------------------
    # PANEL 3 (Bottom-Left): Snead/Yano AlN Neutron Degradation vs SF
    # ------------------------------------------------------------------
    p3 = (24, 752, 1088, h - 24)
    draw_panel(draw, *p3, "3. AlN Phonon Degradation (Snead 2005 / Yano) vs Structural Safety Factor")
    cx0, cy0, cx1, cy1 = p3[0] + 84, p3[1] + 64, p3[2] - 86, p3[3] - 68

    def map3_k(dpa: float, kval: float) -> tuple[int, int]:
        ld = math.log10(max(dpa, 1.0e-8))
        px = cx0 + int((ld - (-8.0)) / 8.0 * (cx1 - cx0))
        py = cy1 - int((kval / 135.0) * (cy1 - cy0))
        return px, py

    def map3_sf(dpa: float, sf: float) -> tuple[int, int]:
        ld = math.log10(max(dpa, 1.0e-8))
        px = cx0 + int((ld - (-8.0)) / 8.0 * (cx1 - cx0))
        py = cy1 - int((sf / 33.75) * (cy1 - cy0))
        return px, py

    for exp_d in (-8, -6, -4, -2, 0):
        tx, _ = map3_k(10.0**exp_d, 0.0)
        draw.line([(tx, cy0), (tx, cy1)], fill=GRID, width=1)
        draw.text((tx - 20, cy1 + 8), f"1e{exp_d}", fill=MUTED, font=F_MONO)
    for kval in (0, 30, 60, 90, 120):
        _, ty = map3_k(1.0e-8, float(kval))
        draw.line([(cx0, ty), (cx1, ty)], fill=GRID, width=1)
        draw.text((cx0 - 44, ty - 7), f"{kval}", fill=BLUE, font=F_MONO_B)
        sf_lbl = kval / 4.0
        draw.text((cx1 + 8, ty - 7), f"{sf_lbl:.0f}x", fill=GREEN, font=F_MONO_B)
    draw.rectangle([cx0, cy0, cx1, cy1], outline=INK, width=2)
    draw.text((cx0 + 270, cy1 + 34), "Fast Neutron Damage in Sintered AlN [dpa] (E > 0.1 MeV)", fill=INK, font=F_LABEL)
    draw.text((p3[0] + 10, cy0 + 8), "k_AlN\nW/mK", fill=BLUE, font=F_MONO_B)
    draw.text((cx1 + 8, cy0 - 20), "AlN SF", fill=GREEN, font=F_MONO_B)

    dpa_grid = np.logspace(-8.0, 0.0, 180)
    k_pts = []
    sf_pts = []
    for dv in dpa_grid:
        kv = aln_k_irradiated(float(dv))
        dt = Q_PEAK_WM2 * T_WALL_M / kv
        sig = (E_ALN_PA * ALPHA_ALN * dt) / (2.0 * (1.0 - NU_ALN)) / 1.0e6
        sfv = SIGMA_FLEX_MPA / sig
        k_pts.append(map3_k(float(dv), kv))
        sf_pts.append(map3_sf(float(dv), sfv))
    draw.line(k_pts, fill=BLUE, width=4)
    # Dashed SF curve
    for i in range(0, len(sf_pts) - 1, 2):
        draw.line([sf_pts[i], sf_pts[i + 1]], fill=GREEN, width=3)

    # Min SF = 3.0x line
    _, y_sf3 = map3_sf(1.0e-8, 3.0)
    draw_dashed_hline(draw, cx0, cx1, y_sf3, RED, width=2)
    draw.text((cx0 + 16, y_sf3 - 20), "Minimum Required AlN Flexural Safety Factor = 3.0x", fill=RED, font=F_MONO_B)

    # Vertical regime markers
    vmarks = [
        (rad.aft_shielded_thruster_case.dpa_aln, "Aft Shield 25 m\n(k=119.9, SF=29.3x)", PURPLE, cy0 + 16, 12),
        (rad.unshielded_10m_case.dpa_aln, "Unshielded 10 m\n(k=20.6, SF=5.0x)", AMBER, cy0 + 82, 10),
        (rad.deep_saturation_case.dpa_aln, "0.5 dpa Sat.\n(k=18.0, SF=4.4x)", RED, cy0 + 206, -188),
    ]
    for dval, txt, col, ybox, dx_off in vmarks:
        vx, _ = map3_k(dval, 0.0)
        draw_dashed_vline(draw, vx, cy0, cy1, col, width=2)
        draw.rectangle([vx + dx_off, ybox, vx + dx_off + 178, ybox + 42], fill=PANEL, outline=col, width=2)
        draw.text((vx + dx_off + 6, ybox + 6), txt, fill=INK, font=F_MONO)

    # Legend Panel 3 (placed cleanly in open mid-left white space)
    leg3 = (cx0 + 16, cy0 + 205, cx0 + 360, cy0 + 265)
    draw.rectangle(leg3, fill=BG, outline=SLATE, width=1)
    draw.line([(leg3[0] + 10, leg3[1] + 16), (leg3[0] + 42, leg3[1] + 16)], fill=BLUE, width=4)
    draw.text((leg3[0] + 50, leg3[1] + 9), "k_AlN(dpa) @ 700 K [W/(m*K)]", fill=INK, font=F_MONO)
    draw_dashed_hline(draw, leg3[0] + 10, leg3[0] + 42, leg3[1] + 40, GREEN, width=3)
    draw.text((leg3[0] + 50, leg3[1] + 33), "AlN Flexural Safety Factor [x]", fill=INK, font=F_MONO)

    # ------------------------------------------------------------------
    # PANEL 4 (Bottom-Right): 25,000-Hour NEP Subsystem Radiation Limits
    # ------------------------------------------------------------------
    p4 = (1112, 752, w - 24, h - 24)
    draw_panel(draw, *p4, "4. 25,000-Hour NEP Subsystem Radiation Limits vs Shielded Fluence")
    dx0, dy0, dx1, dy1 = p4[0] + 94, p4[1] + 64, p4[2] - 38, p4[3] - 78

    def map4_y(fluence: float) -> int:
        lf = math.log10(max(fluence, 1.0e15))
        return dy1 - int((lf - 15.0) / 11.0 * (dy1 - dy0))

    for exp_f in (16, 18, 20, 22, 24, 26):
        ty = map4_y(10.0**exp_f)
        draw.line([(dx0, ty), (dx1, ty)], fill=GRID, width=1)
        draw.text((dx0 - 54, ty - 7), f"1e{exp_f}", fill=MUTED, font=F_MONO)
    draw.rectangle([dx0, dy0, dx1, dy1], outline=INK, width=2)
    draw.text((p4[0] + 10, dy0 + 8), "Fluence\n[n/m2]", fill=INK, font=F_MONO_B)

    bars_data = [
        ("Main Shadow Cone\nSiC PPU Bay (35 m)", rad.ppu_vault_case.fluence_nm2, GREEN),
        ("Aft Shielded\nThruster Bay (25 m)", rad.aft_shielded_thruster_case.fluence_nm2, BLUE),
        ("Unshielded\nClose-Coupled (10 m)", rad.unshielded_10m_case.fluence_nm2, RED),
    ]
    col_w = (dx1 - dx0) // 3
    for idx, (lbl, fval, col) in enumerate(bars_data):
        cx = dx0 + idx * col_w + col_w // 2
        yt = map4_y(fval)
        draw.rectangle([cx - 64, yt, cx + 64, dy1], fill=col, outline=INK, width=2)
        if idx == 0:
            draw.text((cx - 54, yt + 14), f"{fval:.2e}", fill=(255, 255, 255), font=F_MONO_B)
            draw.text((cx - 26, yt + 32), "n/m2", fill=(255, 255, 255), font=F_MONO_B)
        else:
            draw.text((cx - 56, yt - 22), f"{fval:.2e} n/m2", fill=INK, font=F_MONO_B)
        draw.text((cx - 88, dy1 + 10), lbl, fill=INK, font=F_LABEL)

    # Subsystem radiation threshold lines
    limits = [
        (LIMIT_SIC_PPU_NM2, AMBER, "SiC MOSFET PPU Limit (1e17 n/m2) - GOVERNING", -20, dx0 + 14),
        (LIMIT_REBCO_COIL_NM2, PURPLE, "40 K REBCO Coil Jc Limit (1e21 n/m2)", -20, dx0 + 14),
        (LIMIT_ALN_STRUCT_NM2, TEAL, "AlN Swelling Threshold (1e25 n/m2)", +6, dx0 + 14),
    ]
    for lval, col, txt, dy_txt, x_txt in limits:
        ly = map4_y(lval)
        draw_dashed_hline(draw, dx0, dx1, ly, col, width=3)
        draw.text((x_txt, ly + dy_txt), txt, fill=col, font=F_MONO_B)

    img.save(OUT_PATH)
    print(f"Saved v1.3 dashboard: {OUT_PATH} ({OUT_PATH.stat().st_size / 1024:.1f} KB)")
    return OUT_PATH


if __name__ == "__main__":
    generate_v13_dashboard()
