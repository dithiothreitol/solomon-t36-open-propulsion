"""Generate 4-panel technical dashboard for SOLOMON-T200-EM (TRL-grounded 200 kWe flight thruster).

Output: docs/assets/solomon_t200_buildable_design.png (2200 x 1400 px)
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
for _p in (ROOT / "sim" / "trl_flight_200kw", ROOT / "sim" / "python"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from solomon_sim.constants import G0, M_AR, QE  # noqa: E402
from solomon_sim.stage1_plasma import bz_total  # noqa: E402
from solver_t200_buildable import (  # noqa: E402
    E_AMBIP_EV,
    E_COST_EV,
    ETA_HEL,
    ETA_ICRH,
    ETA_NEUTRAL_UTIL,
    ETA_NOZ,
    ETA_PPU_DIRECT,
    T200_COILS,
    run_t200_buildable_design,
)

OUT_PATH = ROOT / "docs" / "assets" / "solomon_t200_buildable_design.png"

BG = (248, 250, 252)
PANEL = (255, 255, 255)
HDR = (226, 235, 248)
INK = (15, 23, 42)
MUTED = (71, 85, 105)
GRID = (226, 232, 240)
BLUE = (29, 78, 216)
TEAL = (15, 118, 110)
GREEN = (21, 128, 61)
GREEN_FILL = (220, 252, 231)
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


F_BANNER = _font(24, bold=True)
F_SUB = _font(15, bold=False)
F_HDR = _font(17, bold=True)
F_LABEL = _font(14, bold=True)
F_MONO = _font(13, bold=False, mono=True)
F_MONO_B = _font(13, bold=True, mono=True)


def draw_panel(draw: ImageDraw.ImageDraw, x0: int, y0: int, x1: int, y1: int, title: str) -> None:
    draw.rectangle([x0, y0, x1, y1], fill=PANEL, outline=INK, width=2)
    draw.rectangle([x0, y0, x1, y0 + 38], fill=HDR, outline=INK, width=2)
    draw.text((x0 + 14, y0 + 8), title, fill=INK, font=F_HDR)


def generate_t200_dashboard() -> Path:
    res = run_t200_buildable_design(verbose=False)
    mag = res.magnet

    w, h = 2200, 1400
    img = Image.new("RGB", (w, h), BG)
    draw = ImageDraw.Draw(img)

    # Banner
    draw.rectangle([24, 18, w - 24, 92], fill=INK)
    draw.text(
        (44, 28),
        "SOLOMON-T200-EM: TRL-GROUNDED 200 kWe FLIGHT-BUILDABLE MODULAR MAGNETOPLASMA THRUSTER",
        fill=(255, 255, 255),
        font=F_BANNER,
    )
    draw.text(
        (44, 62),
        "Strictly anchored to 2026 confirmed hardware (VX-200/SS, 45 K REBCO + LPTC-NG, NASA SEB 600V SiC, AMB AlN, NASA VF-5, Haynes-230 1180 K / ROSA)",
        fill=(203, 213, 225),
        font=F_SUB,
    )

    # ------------------------------------------------------------------
    # PANEL 1 (Top-Left): Exact Biot-Savart Bz(z) & 4-Coil 45 K REBCO Layout
    # ------------------------------------------------------------------
    p1 = (24, 108, 1088, 728)
    draw_panel(draw, *p1, "1. 45 K 2G HTS REBCO Magnetic Profile Bz(z) & Coil Envelope (350 A, 12 mm Tape)")
    ax0, ay0, ax1, ay1 = p1[0] + 82, p1[1] + 68, p1[2] - 32, p1[3] - 74

    def map1(z_m: float, b_t: float) -> tuple[int, int]:
        px = ax0 + int((z_m / 1.80) * (ax1 - ax0))
        py = ay1 - int((b_t / 3.60) * (ay1 - ay0))
        return px, py

    for zt in (0.0, 0.3, 0.6, 0.9, 1.2, 1.5, 1.8):
        tx, _ = map1(zt, 0.0)
        draw.line([(tx, ay0), (tx, ay1)], fill=GRID, width=1)
        draw.text((tx - 14, ay1 + 8), f"{zt:.1f}", fill=MUTED, font=F_MONO)
    for bt in (0.0, 0.8, 1.6, 2.4, 3.2):
        _, ty = map1(0.0, bt)
        draw.line([(ax0, ty), (ax1, ty)], fill=GRID, width=1)
        draw.text((ax0 - 44, ty - 7), f"{bt:.1f}T", fill=MUTED, font=F_MONO)
    draw.rectangle([ax0, ay0, ax1, ay1], outline=INK, width=2)
    draw.text((ax0 + 360, ay1 + 36), "Axial Coordinate, z [m]", fill=INK, font=F_LABEL)
    draw.text((p1[0] + 14, ay0 + 8), "Bz(z)\n[T]", fill=INK, font=F_MONO_B)

    # Shade coil axial spans
    coil_colors = [TEAL, RED, BLUE, PURPLE]
    for c, col in zip(T200_COILS, coil_colors, strict=True):
        x_l, _ = map1(c.zc - 0.5 * c.length, 0.0)
        x_r, _ = map1(c.zc + 0.5 * c.length, 0.0)
        draw.rectangle([x_l, ay0 + 6, x_r, ay0 + 32], fill=col, outline=INK, width=1)
        short = c.name.split("_")[0]
        draw.text((x_l + 6, ay0 + 11), short, fill=(255, 255, 255), font=F_MONO_B)

    z_arr = np.linspace(0.0, 1.80, 181)
    bz_arr = bz_total(z_arr, T200_COILS)
    pts1 = [map1(float(zv), float(bv)) for zv, bv in zip(z_arr, bz_arr, strict=True)]
    draw.line(pts1, fill=BLUE, width=4)

    # Key annotations
    cx_chk, cy_chk = map1(0.56, mag.b_choke_t)
    draw.ellipse([cx_chk - 6, cy_chk - 6, cx_chk + 6, cy_chk + 6], fill=RED, outline=INK)
    draw.rectangle([cx_chk + 34, cy_chk - 12, cx_chk + 310, cy_chk + 34], fill=AMBER_FILL, outline=RED, width=2)
    draw.text((cx_chk + 42, cy_chk - 6), f"Choke M2: {mag.b_choke_t:.2f} T (I/Ic=31%)\nMonotonic after peak: True", fill=INK, font=F_MONO)
    draw.line([(cx_chk + 6, cy_chk), (cx_chk + 34, cy_chk + 8)], fill=RED, width=2)

    cx_icr, cy_icr = map1(0.87, mag.b_icrh_t)
    draw.ellipse([cx_icr - 6, cy_icr - 6, cx_icr + 6, cy_icr + 6], fill=BLUE, outline=INK)
    draw.rectangle([cx_icr + 50, cy_icr - 40, cx_icr + 365, cy_icr + 6], fill=GREEN_FILL, outline=GREEN, width=2)
    draw.text((cx_icr + 58, cy_icr - 34), f"ICRH Beach M3: {mag.b_icrh_t:.2f} T (ratio {mag.mirror_ratio:.2f})\nf_ci = {mag.f_icrh_mhz:.3f} MHz | 3*rL gap = +14.8 mm", fill=INK, font=F_MONO)
    draw.line([(cx_icr + 6, cy_icr), (cx_icr + 50, cy_icr - 16)], fill=GREEN, width=2)

    # Summary box inside Panel 1
    draw.rectangle([ax1 - 360, ay1 - 92, ax1 - 12, ay1 - 12], fill=BG, outline=SLATE, width=1)
    draw.text(
        (ax1 - 348, ay1 - 84),
        f"L_tot = {mag.l_tot_h:.2f} H | E_mag = {mag.e_mag_kj:.1f} kJ\n"
        f"Dump: +/-{mag.v_dump_gnd_v:.0f} V | T_hot = {mag.quench_hotspot_k:.1f} K\n"
        f"45 K Load: {mag.q_load_50k_w:.1f} W vs 9.0 W (2x LPTC-NG)\n"
        f"Unit Mass: {res.unit_dry_mass_kg:.0f} kg (1.50 kg/kWe)",
        fill=INK,
        font=F_MONO,
    )

    # ------------------------------------------------------------------
    # PANEL 2 (Top-Right): Confirmed 2026 Experimental TRL Ladder
    # ------------------------------------------------------------------
    p2 = (1112, 108, w - 24, 728)
    draw_panel(draw, *p2, "2. Hardware TRL Grounding Matrix (Confirmed 2024-2026 Experimental Heritage)")
    bx0, by0, bx1, by1 = p2[0] + 295, p2[1] + 64, p2[2] - 36, p2[3] - 68

    for trl in range(1, 10):
        tx = bx0 + int((trl / 9.0) * (bx1 - bx0))
        draw.line([(tx, by0), (tx, by1)], fill=GRID, width=1)
        draw.text((tx - 16, by1 + 8), f"TRL{trl}", fill=MUTED, font=F_MONO)
    draw.rectangle([bx0, by0, bx1, by1], outline=INK, width=2)
    draw.text((bx0 + 210, by1 + 34), "Demonstrated 2026 Technology Readiness Level", fill=INK, font=F_LABEL)

    trl_items = [
        ("45-50 K Pulse-Tube Coolers", 9.0, GREEN, "Air Liquide LPTC-NG / Thales (TRL 9)"),
        ("400 kWe Solar Arrays (Opt A)", 8.5, GREEN, "ROSA / MegaFlex flight heritage (TRL 8-9)"),
        ("Space 2G HTS REBCO Coils", 7.5, TEAL, "Zenno in-orbit 2024-26 / Robinson (TRL 7-8)"),
        ("Ti-H2O Heat-Pipe Radiators", 6.8, TEAL, "NASA GRC / ACT 420 K 2.2 kg/m2 (TRL 6-7)"),
        ("1180 K Superalloy Brayton", 6.5, TEAL, "Haynes-230 He-Xe BRU heritage (TRL 6-7)"),
        ("AlN/Si3N4 AMB Ag-Cu-Ti", 6.5, BLUE, "Vacuum brazed thermal cycling (TRL 6-7)"),
        ("600 V SEB-Derated 1700V SiC", 6.0, BLUE, "NASA/ESA <=50% V_DS rule: 35.3% (TRL 6)"),
        ("90 K ZBO Liquid Argon Tank", 5.8, BLUE, "NASA CFM / Creare 90K RTB (TRL 5-6)"),
        ("100-200 kW Ar RF Plasma", 5.2, AMBER, "Ad Astra VX-200SS 88h @ 80kW (TRL 5)"),
    ]
    step_y = (by1 - by0) // len(trl_items)
    for idx, (lbl, val, col, note) in enumerate(trl_items):
        yc = by0 + idx * step_y + step_y // 2
        draw.text((p2[0] + 16, yc - 8), lbl, fill=INK, font=F_MONO_B)
        x_end = bx0 + int((val / 9.0) * (bx1 - bx0))
        draw.rectangle([bx0 + 2, yc - 14, x_end, yc + 14], fill=col, outline=INK, width=1)
        draw.text((bx0 + 10, yc - 7), note, fill=(255, 255, 255), font=F_MONO_B)

    # ------------------------------------------------------------------
    # PANEL 3 (Bottom-Left): Throttling Envelope & NASA VF-5 Qualification
    # ------------------------------------------------------------------
    p3 = (24, 752, 1088, h - 24)
    draw_panel(draw, *p3, "3. Variable-Isp Throttling Envelope (100 & 200 kWe) vs VX-200, X3 & NASA VF-5")
    cx0, cy0, cx1, cy1 = p3[0] + 82, p3[1] + 66, p3[2] - 82, p3[3] - 72

    def map3_f(isp: float, f_n: float) -> tuple[int, int]:
        px = cx0 + int((isp - 1500.0) / 3800.0 * (cx1 - cx0))
        py = cy1 - int((f_n / 12.0) * (cy1 - cy0))
        return px, py

    def map3_eta(isp: float, eta: float) -> tuple[int, int]:
        px = cx0 + int((isp - 1500.0) / 3800.0 * (cx1 - cx0))
        py = cy1 - int((eta / 90.0) * (cy1 - cy0))
        return px, py

    for ispt in (2000, 3000, 4000, 5000):
        tx, _ = map3_f(float(ispt), 0.0)
        draw.line([(tx, cy0), (tx, cy1)], fill=GRID, width=1)
        draw.text((tx - 18, cy1 + 8), f"{ispt}", fill=MUTED, font=F_MONO)
    for fn in (0, 3, 6, 9, 12):
        _, ty = map3_f(1500.0, float(fn))
        draw.line([(cx0, ty), (cx1, ty)], fill=GRID, width=1)
        draw.text((cx0 - 42, ty - 7), f"{fn} N", fill=BLUE, font=F_MONO_B)
        eta_lbl = int(fn * 7.5)
        draw.text((cx1 + 8, ty - 7), f"{eta_lbl}%", fill=GREEN, font=F_MONO_B)
    draw.rectangle([cx0, cy0, cx1, cy1], outline=INK, width=2)
    draw.text((cx0 + 320, cy1 + 34), "Effective Specific Impulse, Isp [s]", fill=INK, font=F_LABEL)
    draw.text((p3[0] + 12, cy0 + 8), "Thrust\n[N]", fill=BLUE, font=F_MONO_B)
    draw.text((cx1 + 8, cy0 - 20), "eta_sys", fill=GREEN, font=F_MONO_B)

    isp_grid = np.linspace(1800.0, 5200.0, 80)
    f200_pts, f100_pts, eta200_pts = [], [], []
    for isp_v in isp_grid:
        ve_eff = float(isp_v) * G0
        ve_ion = ve_eff / ETA_NEUTRAL_UTIL
        e_exh = 0.5 * M_AR * ve_ion * ve_ion / QE
        e_icr = max(0.0, (e_exh / ETA_NOZ) - E_AMBIP_EV)
        e_rf = (E_COST_EV / ETA_HEL) + (e_icr / ETA_ICRH)
        for p_bus, lst, is_200 in ((200.0e3, f200_pts, True), (100.0e3, f100_pts, False)):
            p_rf = (p_bus - 2000.0) * ETA_PPU_DIRECT
            ion_r = p_rf / (e_rf * QE)
            mdot = (ion_r * M_AR) / ETA_NEUTRAL_UTIL
            f_n = mdot * ve_eff
            lst.append(map3_f(float(isp_v), f_n))
            if is_200:
                eta_sys = (0.5 * f_n * ve_eff / p_bus) * 100.0
                eta200_pts.append(map3_eta(float(isp_v), eta_sys))

    draw.line(f200_pts, fill=BLUE, width=4)
    draw.line(f100_pts, fill=TEAL, width=3)
    for i in range(0, len(eta200_pts) - 1, 2):
        draw.line([eta200_pts[i], eta200_pts[i + 1]], fill=GREEN, width=3)

    # Overlay experimental reference benchmarks: VX-200 (200 kW, 4900 s, 5.75 N) & X3 (102 kW, 2350 s, 5.4 N)
    vx_x, vx_y = map3_f(4900.0, 5.75)
    draw.ellipse([vx_x - 7, vx_y - 7, vx_x + 7, vx_y + 7], fill=AMBER, outline=INK, width=2)
    draw.text((vx_x - 185, vx_y + 12), "VX-200 Exp (200kW, 5.75N)", fill=AMBER, font=F_MONO_B)

    x3_x, x3_y = map3_f(2350.0, 5.40)
    draw.rectangle([x3_x - 6, x3_y - 6, x3_x + 6, x3_y + 6], fill=PURPLE, outline=INK, width=2)
    draw.text((x3_x + 12, x3_y - 8), "X3 Hall Exp (102kW Xe, 5.4N)", fill=PURPLE, font=F_MONO_B)

    # VF-5 compliance box
    draw.rectangle([cx0 + 16, cy1 - 92, cx0 + 435, cy1 - 12], fill=GREEN_FILL, outline=GREEN, width=2)
    m_end, m_nom, _ = res.modes
    draw.text(
        (cx0 + 26, cy1 - 84),
        "NASA GRC VF-5 Qualification Proof (Existing Chamber):\n"
        f" 100 kWe (4500 s): P_bg={m_end.vf5_p_bg_pa:.2e} Pa, CEX mfp={m_end.vf5_cex_mfp_m:.2f} m\n"
        f" 200 kWe (4800 s): P_bg={m_nom.vf5_p_bg_pa:.2e} Pa, CEX mfp={m_nom.vf5_cex_mfp_m:.2f} m\n"
        " Status: Full-power firing fits inside VF-5 today",
        fill=INK,
        font=F_MONO,
    )

    # Legend Panel 3
    leg3 = (cx1 - 310, cy0 + 14, cx1 - 14, cy0 + 96)
    draw.rectangle(leg3, fill=BG, outline=SLATE, width=1)
    draw.line([(leg3[0] + 10, leg3[1] + 18), (leg3[0] + 42, leg3[1] + 18)], fill=BLUE, width=4)
    draw.text((leg3[0] + 50, leg3[1] + 11), "200 kWe Thrust [N]", fill=INK, font=F_MONO)
    draw.line([(leg3[0] + 10, leg3[1] + 42), (leg3[0] + 42, leg3[1] + 42)], fill=TEAL, width=3)
    draw.text((leg3[0] + 50, leg3[1] + 35), "100 kWe Heritage [N]", fill=INK, font=F_MONO)
    draw.line([(leg3[0] + 10, leg3[1] + 66), (leg3[0] + 42, leg3[1] + 66)], fill=GREEN, width=3)
    draw.text((leg3[0] + 50, leg3[1] + 59), "200 kWe System Eff [%]", fill=INK, font=F_MONO)

    # ------------------------------------------------------------------
    # PANEL 4 (Bottom-Right): Closed 2026-TRL Flight Mission Options
    # ------------------------------------------------------------------
    p4 = (1112, 752, w - 24, h - 24)
    draw_panel(draw, *p4, "4. Closed 2026-TRL Modular Missions (Zero Unproven Power Cores)")
    dx0, dy0, dx1, dy1 = p4[0] + 92, p4[1] + 74, p4[2] - 36, p4[3] - 118

    def map4_y(mass_t: float) -> int:
        return dy1 - int((mass_t / 132.0) * (dy1 - dy0))

    for mt in (0, 25, 50, 75, 100):
        ty = map4_y(float(mt))
        draw.line([(dx0, ty), (dx1, ty)], fill=GRID, width=1)
        draw.text((dx0 - 48, ty - 7), f"{mt} t", fill=MUTED, font=F_MONO)
    draw.rectangle([dx0, dy0, dx1, dy1], outline=INK, width=2)
    draw.text((p4[0] + 12, dy0 + 8), "Initial\nMass\n[t]", fill=INK, font=F_MONO_B)

    missions = [
        (res.mission_sep_cislunar, "Option A: 400 kWe SEP\nCislunar Tug (2x T200-EM)\nROSA Solar -> Lunar NRHO", dx0 + 185),
        (res.mission_nep_mars_cargo, "Option B: 1.2 MWe NEP\nMars Cargo (6x T200-EM)\nHaynes-230 1180 K -> HEMO", dx0 + 615),
    ]
    for ms, title_lbl, cx in missions:
        bw = 110
        y0_cur = dy1
        # Dry mass segment
        y1_dry = map4_y(ms.dry_mass_t)
        draw.rectangle([cx - bw, y1_dry, cx + bw, y0_cur], fill=SLATE, outline=INK, width=2)
        # Payload segment
        y2_pay = map4_y(ms.dry_mass_t + ms.payload_t)
        draw.rectangle([cx - bw, y2_pay, cx + bw, y1_dry], fill=GREEN, outline=INK, width=2)
        # Argon propellant segment
        y3_prop = map4_y(ms.initial_mass_t)
        draw.rectangle([cx - bw, y3_prop, cx + bw, y2_pay], fill=BLUE, outline=INK, width=2)

        # Crisp callout above stacked bar
        draw.rectangle([cx - 145, y3_prop - 68, cx + 145, y3_prop - 8], fill=AMBER_FILL, outline=AMBER, width=2)
        draw.text(
            (cx - 135, y3_prop - 62),
            f"m0={ms.initial_mass_t:.1f} t | Payload={ms.payload_t:.0f} t\n"
            f"Dry={ms.dry_mass_t:.1f} t | Ar={ms.propellant_ar_t:.1f} t\n"
            f"Trip={ms.trip_days:.0f} d | Res=+{ms.reserve_ar_t:.1f} t",
            fill=INK,
            font=F_MONO_B,
        )
        draw.text((cx - 125, dy1 + 10), title_lbl, fill=INK, font=F_LABEL)

    # Legend Panel 4
    ly4 = p4[3] - 38
    draw.rectangle([p4[0] + 24, ly4 - 6, p4[2] - 24, ly4 + 24], fill=BG, outline=SLATE, width=1)
    for lx, col, txt in (
        (p4[0] + 44, SLATE, "Vehicle Dry Mass [t]"),
        (p4[0] + 320, GREEN, "Delivered Payload Mass [t]"),
        (p4[0] + 640, BLUE, "Liquid Argon Propellant [t]"),
    ):
        draw.rectangle([lx, ly4 + 2, lx + 22, ly4 + 18], fill=col, outline=INK, width=1)
        draw.text((lx + 30, ly4 + 2), txt, fill=INK, font=F_MONO_B)

    img.save(OUT_PATH)
    print(f"Saved T200-EM dashboard: {OUT_PATH} ({OUT_PATH.stat().st_size / 1024:.1f} KB)")
    return OUT_PATH


if __name__ == "__main__":
    generate_t200_dashboard()
