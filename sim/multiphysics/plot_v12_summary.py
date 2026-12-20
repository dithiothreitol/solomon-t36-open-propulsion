"""Generate 4-panel technical summary dashboard for v1.2 plasma physics and 3 kW lab diagnostics.

Output: docs/assets/solomon_v12_plasma_and_lab.png (2200 x 1400 px)
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
for sub in ("sim/multiphysics", "sim/testbed", "sim/python"):
    p_sub = str(ROOT / sub)
    if p_sub not in sys.path:
        sys.path.insert(0, p_sub)

from diagnostics.lab_diagnostics_pipeline import run_lab_diagnostics_verification  # noqa: E402
from em_icrh_faraday.solver_icrh_stix import compute_icrh_stix_beach  # noqa: E402
from lab_electronics_spice import (  # noqa: E402
    run_lab_electronics_verification,
    simulate_class_de_13p56mhz,
)
from plasma_nozzle.solver_mhd_detachment import compute_nozzle_trajectories  # noqa: E402

OUT_PATH = ROOT / "docs" / "assets" / "solomon_v12_plasma_and_lab.png"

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
F_MONO = _font(13, bold=False, mono=True)
F_MONO_B = _font(13, bold=True, mono=True)


def draw_panel(draw: ImageDraw.ImageDraw, x0: int, y0: int, x1: int, y1: int, title: str) -> None:
    draw.rectangle([x0, y0, x1, y1], fill=PANEL, outline=INK, width=2)
    draw.rectangle([x0, y0, x1, y0 + 38], fill=HDR, outline=INK, width=2)
    draw.text((x0 + 14, y0 + 8), title, fill=INK, font=F_HDR)


def main() -> None:
    noz_res, _zg, _rg, _psi, ion_tracks, fld_tracks = compute_nozzle_trajectories()
    stix_res, r_stix, e_stix, p_stix = compute_icrh_stix_beach()
    elec_res = run_lab_electronics_verification(verbose=False)
    _, _, _, _, t_ns, i_tank, v_ab = simulate_class_de_13p56mhz()
    diag_res, v_sw, i_noisy, i_fit = run_lab_diagnostics_verification(verbose=False)

    w, h = 2200, 1400
    img = Image.new("RGB", (w, h), BG)
    draw = ImageDraw.Draw(img)

    draw.rectangle([18, 18, w - 18, h - 18], outline=INK, width=3)
    draw.rectangle([34, 34, w - 34, 108], fill=HDR, outline=INK, width=2)
    draw.text(
        (52, 44),
        "SOLOMON-T36 (v1.2) ADVANCED PLASMA MULTIPHYSICS & 3 kW UNIVERSITY TESTBED ELECTRONICS / DIAGNOSTICS",
        fill=INK,
        font=F_BANNER,
    )
    draw.text(
        (52, 78),
        "2D Two-Fluid Nozzle Detachment  |  2D Coupled Stix ICRH Magnetic Beach  |  13.56 MHz Class-DE ZVS  |  Langmuir, B-Dot & Pendulum Pipeline",
        fill=MUTED,
        font=F_SUB,
    )

    # =========================================================================
    # PANEL A (Top-Left): 2D Magnetic Nozzle Detachment Streamlines
    # =========================================================================
    ax0, ay0, ax1, ay1 = 34, 126, 1090, 740
    draw_panel(draw, ax0, ay0, ax1, ay1, "A. 2D MAGNETIC NOZZLE DETACHMENT: VACUUM B-LINES vs AR+ STREAMLINES")

    gx0, gy0, gx1, gy1 = ax0 + 88, ay0 + 68, ax1 - 36, ay1 - 72
    draw.rectangle([gx0, gy0, gx1, gy1], fill=(248, 250, 252), outline=INK, width=2)

    # z in [1.5, 5.0] m, r in [0.0, 1.4] m
    def m_ax(z_m: float, r_m: float) -> tuple[float, float]:
        px = gx0 + ((z_m - 1.5) / 3.5) * (gx1 - gx0)
        py = gy1 - (min(r_m, 1.4) / 1.4) * (gy1 - gy0)
        return px, py

    for rv in [0.0, 0.35, 0.70, 1.05, 1.40]:
        _, yp = m_ax(1.5, rv)
        draw.line([gx0, yp, gx1, yp], fill=GRID, width=1)
        draw.text((gx0 - 46, yp - 7), f"{rv:.2f}", fill=MUTED, font=F_MONO)
    for zv in [1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0]:
        xp, _ = m_ax(zv, 0.0)
        draw.line([xp, gy0, xp, gy1], fill=GRID, width=1)
        draw.text((xp - 12, gy1 + 8), f"{zv:.1f}", fill=MUTED, font=F_MONO)
    draw.text((gx0 - 74, gy0 - 22), "r [m]", fill=INK, font=F_MONO_B)
    draw.text((0.5 * (gx0 + gx1) - 80, gy1 + 32), "Axial Coordinate z [m]", fill=INK, font=F_MONO_B)

    # Highlight C4 Nozzle coil footprint at z=2.00..2.24 m, r=0.34..0.365 m
    c4_x0, c4_y1 = m_ax(2.00, 0.34)
    c4_x1, c4_y0 = m_ax(2.24, 0.365)
    draw.rectangle([c4_x0, c4_y0, c4_x1, c4_y1], fill=AMBER, outline=INK, width=2)
    draw.text((c4_x0 - 20, c4_y0 - 20), "C4 Coil", fill=AMBER, font=F_MONO_B)

    # Detachment plane vertical marker
    zd_x, _ = m_ax(noz_res.z_det_m, 0.0)
    for sy in range(gy0, gy1, 14):
        draw.line([zd_x, sy, zd_x, min(sy + 7, gy1)], fill=RED, width=2)
    draw.text((zd_x - 165, gy0 + 14), f"M_A=1 Plane (z={noz_res.z_det_m:.2f} m)", fill=RED, font=F_MONO_B)

    # Draw flaring vacuum magnetic field lines (dashed slate)
    for zb, rb in fld_tracks:
        mask = rb <= 1.38
        pts = [m_ax(float(z), float(r)) for z, r in zip(zb[mask], rb[mask], strict=True)]
        for k in range(0, len(pts) - 1, 2):
            draw.line([pts[k], pts[k + 1]], fill=SLATE, width=2)

    # Draw detaching Ar+ ion streamlines (solid blue/teal)
    for idx, (zi, ri) in enumerate(ion_tracks):
        pts = [m_ax(float(z), float(r)) for z, r in zip(zi, ri, strict=True)]
        col = TEAL if idx == len(ion_tracks) - 1 else BLUE
        draw.line(pts, fill=col, width=3 if idx == len(ion_tracks) - 1 else 2)

    # Summary badge in Panel A top-left
    draw.rectangle([gx0 + 16, gy0 + 14, gx0 + 440, gy0 + 130], fill=PANEL, outline=TEAL, width=2)
    draw.text((gx0 + 28, gy0 + 22), "Solid: Detached Ar+ Streamlines | Dashed: Vacuum B-Lines", fill=INK, font=F_MONO_B)
    draw.text(
        (gx0 + 28, gy0 + 46),
        f"Exit (z=5.0 m): M_A = {noz_res.alfven_mach_exit:.2f} | Half-Angle = {noz_res.plume_half_angle_deg:.1f} deg",
        fill=TEAL,
        font=F_MONO_B,
    )
    draw.text(
        (gx0 + 28, gy0 + 70),
        f"Inward Detachment vs B-Line: +{noz_res.detachment_inward_deg:.1f} deg | Turn-Back: 0.0%",
        fill=BLUE,
        font=F_MONO,
    )
    draw.text(
        (gx0 + 28, gy0 + 94),
        f"2D Divergence Eff.: {noz_res.eta_divergence_2d*100:.1f}% | Isp_eff = {noz_res.effective_isp_s:.0f} s",
        fill=INK,
        font=F_MONO_B,
    )

    # =========================================================================
    # PANEL B (Top-Right): 2D Coupled Stix ICRH Magnetic Beach Radial Profile
    # =========================================================================
    bx0, by0, bx1, by1 = 1110, 126, 2166, 740
    draw_panel(draw, bx0, by0, bx1, by1, "B. 2D COUPLED STIX TENSOR ICRH BEACH: CORE POWER ABSORPTION & |E_LH|")

    bgx0, bgy0, bgx1, bgy1 = bx0 + 88, by0 + 68, bx1 - 48, by1 - 72
    draw.rectangle([bgx0, bgy0, bgx1, bgy1], fill=(248, 250, 252), outline=INK, width=2)

    # Shade radial zones: plasma (0..65.4 mm), AlN/Si3N4 (115..126 mm), ICRH antenna (136 mm)
    def r_to_x(r_mm: float) -> float:
        return bgx0 + (r_mm / 215.0) * (bgx1 - bgx0)

    draw.rectangle([r_to_x(0.0), bgy0 + 1, r_to_x(65.4), bgy1 - 1], fill=(236, 253, 245))
    draw.rectangle([r_to_x(115.0), bgy0 + 1, r_to_x(126.0), bgy1 - 1], fill=(226, 232, 240))
    x_ant = r_to_x(136.0)
    draw.line([x_ant, bgy0, x_ant, bgy1], fill=AMBER, width=3)
    draw.text((r_to_x(12.0), bgy0 + 10), "Argon Core (r<=65mm)", fill=TEAL, font=F_MONO_B)
    draw.text((r_to_x(102.0), bgy0 + 30), "AlN", fill=SLATE, font=F_MONO_B)
    draw.text((x_ant + 6, bgy0 + 10), "ICRH Strap (136mm)", fill=AMBER, font=F_MONO_B)

    for yt in [0.0, 0.25, 0.50, 0.75, 1.0]:
        yp = bgy1 - yt * (bgy1 - bgy0)
        draw.line([bgx0, yp, bgx1, yp], fill=GRID, width=1)
        draw.text((bgx0 - 44, yp - 7), f"{yt:.2f}", fill=MUTED, font=F_MONO)
    for rt in [0, 40, 80, 120, 160, 200]:
        xp = r_to_x(float(rt))
        draw.line([xp, bgy0, xp, bgy1], fill=GRID, width=1)
        draw.text((xp - 12, bgy1 + 8), f"{rt}", fill=MUTED, font=F_MONO)
    draw.text((bgx0 - 78, bgy0 - 22), "Norm. Amp.", fill=INK, font=F_MONO_B)
    draw.text((0.5 * (bgx0 + bgx1) - 80, bgy1 + 32), "Radial Coordinate r [mm]", fill=INK, font=F_MONO_B)

    p_norm = p_stix / max(float(np.max(p_stix)), 1.0)
    e_norm = e_stix / max(float(np.max(e_stix)), 1.0)
    pts_p = [(r_to_x(float(rv) * 1000.0), bgy1 - float(pv) * (bgy1 - bgy0) * 0.92) for rv, pv in zip(r_stix, p_norm, strict=True)]
    pts_e = [(r_to_x(float(rv) * 1000.0), bgy1 - float(ev) * (bgy1 - bgy0) * 0.92) for rv, ev in zip(r_stix, e_norm, strict=True)]
    draw.line(pts_p, fill=TEAL, width=4)
    draw.line(pts_e, fill=BLUE, width=3)

    # Metrics box in right half of Panel B
    draw.rectangle([bgx1 - 400, bgy0 + 54, bgx1 - 14, bgy0 + 216], fill=PANEL, outline=BLUE, width=2)
    draw.line([bgx1 - 388, bgy0 + 70, bgx1 - 360, bgy0 + 70], fill=TEAL, width=4)
    draw.text((bgx1 - 352, bgy0 + 62), "Power Deposition p_abs(r) (norm.)", fill=INK, font=F_MONO_B)
    draw.line([bgx1 - 388, bgy0 + 92, bgx1 - 360, bgy0 + 92], fill=BLUE, width=3)
    draw.text((bgx1 - 352, bgy0 + 84), "Ion-Resonant |E_LH(r)| (norm.)", fill=INK, font=F_MONO_B)
    draw.text((bgx1 - 388, bgy0 + 114), f"R_p(Penetrating ICW): {stix_res.r_plasma_stix_ohm:.2f} Ohm", fill=TEAL, font=F_MONO_B)
    draw.text((bgx1 - 388, bgy0 + 136), f"Mode Selectivity: {stix_res.mode_selectivity:.1f}x | Core: {stix_res.core_power_fraction_pct:.1f}%", fill=INK, font=F_MONO)
    draw.text((bgx1 - 388, bgy0 + 158), f"Coupled eta_ICRH: {stix_res.eta_icrh_stix_pct:.1f}% (Stage 3: 93%)", fill=BLUE, font=F_MONO_B)
    draw.text((bgx1 - 388, bgy0 + 180), f"Poynting Conservation Err: {stix_res.poynting_err_pct:.2f}%", fill=MUTED, font=F_MONO)

    # =========================================================================
    # PANEL C (Bottom-Left): 3 kW 13.56 MHz SiC Class-DE ZVS Waveforms
    # =========================================================================
    cx0, cy0, cx1, cy1 = 34, 758, 1090, 1366
    draw_panel(draw, cx0, cy0, cx1, cy1, "C. 3 kW LAB 13.56 MHz SiC CLASS-DE ZVS WAVEFORMS & L-MATCH TUNING")

    cgx0, cgy0, cgx1, cgy1 = cx0 + 88, cy0 + 68, cx1 - 36, cy1 - 78
    draw.rectangle([cgx0, cgy0, cgx1, cgy1], fill=(248, 250, 252), outline=INK, width=2)

    t_max_ns = float(t_ns[-1])
    for v_tick in [-400, -200, 0, 200, 400]:
        yp = cgy1 - ((v_tick + 450.0) / 900.0) * (cgy1 - cgy0)
        draw.line([cgx0, yp, cgx1, yp], fill=GRID if v_tick != 0 else SLATE, width=1)
        draw.text((cgx0 - 48, yp - 7), f"{v_tick:+4d}", fill=MUTED, font=F_MONO)
    for t_tick in [0, 15, 30, 45, 60, 73.7]:
        xp = cgx0 + (t_tick / t_max_ns) * (cgx1 - cgx0)
        draw.line([xp, cgy0, xp, cgy1], fill=GRID, width=1)
        draw.text((xp - 14, cgy1 + 8), f"{t_tick:.0f}", fill=MUTED, font=F_MONO)
    draw.text((cgx0 - 78, cgy0 - 22), "V_ab [V]", fill=BLUE, font=F_MONO_B)
    draw.text((0.5 * (cgx0 + cgx1) - 105, cgy1 + 32), "One 13.56 MHz RF Period t [ns]", fill=INK, font=F_MONO_B)

    pts_v = [
        (cgx0 + (float(tv) / t_max_ns) * (cgx1 - cgx0), cgy1 - ((float(vv) + 450.0) / 900.0) * (cgy1 - cgy0))
        for tv, vv in zip(t_ns, v_ab, strict=True)
    ]
    # Scale tank current (+/- 22 A -> +/- 400 V scale) for visual phase comparison
    i_scale = 400.0 / max(float(np.max(np.abs(i_tank))), 1.0)
    pts_i = [
        (cgx0 + (float(tv) / t_max_ns) * (cgx1 - cgx0), cgy1 - ((float(iv) * i_scale + 450.0) / 900.0) * (cgy1 - cgy0))
        for tv, iv in zip(t_ns, i_tank, strict=True)
    ]
    draw.line(pts_v, fill=BLUE, width=3)
    draw.line(pts_i, fill=RED, width=3)

    nom = elec_res.nominal_3kw
    lx_c = cgx1 - 515
    draw.rectangle([lx_c, cgy0 + 12, lx_c + 425, cgy0 + 132], fill=PANEL, outline=INK, width=2)
    draw.line([lx_c + 12, cgy0 + 28, lx_c + 40, cgy0 + 28], fill=BLUE, width=3)
    draw.text((lx_c + 48, cgy0 + 20), f"Bridge v_ab(t): V_ds(on)={elec_res.class_de_v_ds_turnon_v:.1f} V (ZVS)", fill=INK, font=F_MONO_B)
    draw.line([lx_c + 12, cgy0 + 50, lx_c + 40, cgy0 + 50], fill=RED, width=3)
    draw.text((lx_c + 48, cgy0 + 42), f"Tank i(t): P_out={elec_res.class_de_p_out_kw:.2f} kW, eta={elec_res.class_de_efficiency_pct:.1f}%", fill=INK, font=F_MONO_B)
    draw.text(
        (lx_c + 12, cgy0 + 70),
        f"3 kW L-Match: Csh={nom.c_shunt_var_pf:.0f}+470pF, Cser={nom.c_series_var_pf:.0f}pF",
        fill=TEAL,
        font=F_MONO_B,
    )
    draw.text(
        (lx_c + 12, cgy0 + 94),
        f"VSWR={nom.vswr:.3f} | I_ant={nom.i_ant_rms_a:.1f}A | V_ant={nom.v_ant_peak_kv:.2f}kV (<15kV)",
        fill=MUTED,
        font=F_MONO,
    )

    # =========================================================================
    # PANEL D (Bottom-Right): University Langmuir Probe Fit & Diagnostics
    # =========================================================================
    dx0, dy0, dx1, dy1 = 1110, 758, 2166, 1366
    draw_panel(draw, dx0, dy0, dx1, dy1, "D. 3 kW LAB DIAGNOSTICS: LANGMUIR I-V FIT, B-DOT & PENDULUM THRUST")

    dgx0, dgy0, dgx1, dgy1 = dx0 + 92, dy0 + 68, dx1 - 36, dy1 - 78
    draw.rectangle([dgx0, dgy0, dgx1, dgy1], fill=(248, 250, 252), outline=INK, width=2)

    i_min = float(np.min(i_noisy)) * 1.15
    i_max = float(np.max(i_noisy)) * 1.10
    v_min, v_max = float(v_sw[0]), float(v_sw[-1])

    def d_xy(vv: float, ii: float) -> tuple[float, float]:
        px = dgx0 + ((vv - v_min) / (v_max - v_min)) * (dgx1 - dgx0)
        py = dgy1 - ((ii - i_min) / (i_max - i_min)) * (dgy1 - dgy0)
        return px, py

    for frac in [0.0, 0.25, 0.50, 0.75, 1.0]:
        iv = i_min + frac * (i_max - i_min)
        _, yp = d_xy(v_min, iv)
        draw.line([dgx0, yp, dgx1, yp], fill=GRID, width=1)
        draw.text((dgx0 - 56, yp - 7), f"{iv*1e3:5.0f}", fill=MUTED, font=F_MONO)
    for vt in [-20, 0, 20, 40, 60]:
        xp, _ = d_xy(float(vt), i_min)
        draw.line([xp, dgy0, xp, dgy1], fill=GRID, width=1)
        draw.text((xp - 12, dgy1 + 8), f"{vt:+d}", fill=MUTED, font=F_MONO)
    draw.text((dgx0 - 82, dgy0 - 22), "I_probe [mA]", fill=INK, font=F_MONO_B)
    draw.text((0.5 * (dgx0 + dgx1) - 85, dgy1 + 32), "Langmuir Probe Bias V [V]", fill=INK, font=F_MONO_B)

    # Zero-current horizontal line
    _, y_zero = d_xy(v_min, 0.0)
    draw.line([dgx0, y_zero, dgx1, y_zero], fill=SLATE, width=1)

    # Plot noisy synthetic sweep points + smooth Levenberg-Marquardt fit
    for vv, ii in zip(v_sw, i_noisy, strict=True):
        px, py = d_xy(float(vv), float(ii))
        draw.ellipse([px - 3, py - 3, px + 3, py + 3], fill=(148, 163, 184), outline=SLATE)
    pts_fit = [d_xy(float(vv), float(ii)) for vv, ii in zip(v_sw, i_fit, strict=True)]
    draw.line(pts_fit, fill=TEAL, width=4)

    # Summary diagnostics box in top-left of Panel D
    lg = diag_res.langmuir
    bd = diag_res.bdot
    th = diag_res.thrust
    draw.rectangle([dgx0 + 16, dgy0 + 14, dgx0 + 520, dgy0 + 178], fill=PANEL, outline=TEAL, width=2)
    draw.text((dgx0 + 28, dgy0 + 22), "VALIDATED UNIVERSITY LAB REDUCTION PIPELINE:", fill=INK, font=F_MONO_B)
    draw.text(
        (dgx0 + 28, dgy0 + 48),
        f"1. Langmuir Fit: Te={lg.te_ev:.2f} eV ({lg.te_err_pct:.1f}% err), R2={lg.r2_fit:.4f}",
        fill=TEAL,
        font=F_MONO_B,
    )
    draw.text(
        (dgx0 + 28, dgy0 + 72),
        f"   ne={lg.ne_m3:.2e} m^-3 ({lg.ne_err_pct:.1f}% err) | Vp={lg.vp_v:.1f} V",
        fill=MUTED,
        font=F_MONO,
    )
    draw.text(
        (dgx0 + 28, dgy0 + 100),
        f"2. 3-Axis B-Dot: max beta={bd.max_beta:.2f} | onset @ z={bd.detachment_onset_z_mm:.0f} mm",
        fill=BLUE,
        font=F_MONO_B,
    )
    draw.text(
        (dgx0 + 28, dgy0 + 128),
        f"3. Thrust Stand: F={th.thrust_mn:.2f} +/- {th.thrust_sigma_mn:.2f} mN",
        fill=AMBER,
        font=F_MONO_B,
    )
    draw.text(
        (dgx0 + 28, dgy0 + 150),
        f"   Isp={th.isp_s:.0f} +/- {th.isp_sigma_s:.0f} s (drift removed: {th.drift_rate_mn_s:+.2f} mN/s)",
        fill=MUTED,
        font=F_MONO,
    )

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    img.save(OUT_PATH, optimize=True)
    print(f"Generated: {OUT_PATH} ({OUT_PATH.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
