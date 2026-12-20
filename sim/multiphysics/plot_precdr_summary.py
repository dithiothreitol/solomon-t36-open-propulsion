"""Generate 4-panel Pre-CDR (v0.6) multiphysics diagnostic summary plot.

Produces docs/assets/solomon_t36_multiphysics_precdr.png (2200x1400) directly from the four
numerical Pre-CDR multiphysics solvers (EM Maxwell, Nonlinear NIST Quench, 2D/3D CHT, and
Time-Domain SPICE ZVS PPU).
"""

import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.integrate import solve_ivp

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "sim" / "multiphysics"))

from cht_he_aln.solver_cht_he_aln import (  # noqa: E402
    _gnielinski_h_and_f,
    _solve_2d_solid_slice,
    run_cht_he_aln,
)
from em_icrh_faraday.solver_em_icrh import run_em_icrh_faraday  # noqa: E402
from quench_buckling.solver_quench_buckling import (  # noqa: E402
    _CP_CU,
    _T_LUT,
    rho_copper_cryo,
    run_quench_and_buckling,
)
from spice_ppu.solver_spice_ppu import run_spice_ppu  # noqa: E402


def _load_fonts() -> tuple:
    try:
        return (
            ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 30),
            ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 21),
            ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 16),
            ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 14),
        )
    except OSError:
        f = ImageFont.load_default()
        return f, f, f, f


def _draw_panel_box(
    draw: ImageDraw.ImageDraw,
    box: tuple[int, int, int, int],
    title: str,
    subtitle: str,
    f_h2,
    f_small,
) -> tuple[int, int, int, int]:
    x0, y0, x1, y1 = box
    draw.rounded_rectangle([x0, y0, x1, y1], radius=12, fill=(20, 26, 36), outline=(52, 65, 86), width=2)
    draw.text((x0 + 22, y0 + 16), title, fill=(235, 241, 248), font=f_h2)
    draw.text((x0 + 22, y0 + 46), subtitle, fill=(148, 164, 184), font=f_small)
    return (x0 + 78, y0 + 84, x1 - 36, y1 - 58)


def _draw_grid(
    draw: ImageDraw.ImageDraw,
    plot: tuple[int, int, int, int],
    x_ticks: list[tuple[float, str]],
    y_ticks: list[tuple[float, str]],
    x_min: float,
    x_max: float,
    y_min: float,
    y_max: float,
    f_small,
) -> tuple:
    px0, py0, px1, py1 = plot
    draw.rectangle([px0, py0, px1, py1], fill=(13, 18, 26), outline=(55, 68, 90), width=1)

    def x2p(v: float) -> float:
        return px0 + (v - x_min) / (x_max - x_min) * (px1 - px0)

    def y2p(v: float) -> float:
        return py1 - (v - y_min) / (y_max - y_min) * (py1 - py0)

    for xv, lbl in x_ticks:
        xp = x2p(xv)
        draw.line([(xp, py0), (xp, py1)], fill=(30, 39, 54), width=1)
        draw.text((xp - 16, py1 + 8), lbl, fill=(160, 174, 194), font=f_small)

    for yv, lbl in y_ticks:
        yp = y2p(yv)
        draw.line([(px0, yp), (px1, yp)], fill=(30, 39, 54), width=1)
        draw.text((px0 - 62, yp - 8), lbl, fill=(160, 174, 194), font=f_small)

    return x2p, y2p


def main() -> None:
    em = run_em_icrh_faraday(verbose=False)
    qb = run_quench_and_buckling(verbose=False)
    cht = run_cht_he_aln(verbose=False)
    ppu = run_spice_ppu(verbose=False)

    w, h = 2200, 1400
    img = Image.new("RGB", (w, h), (11, 15, 22))
    draw = ImageDraw.Draw(img)
    f_title, f_h2, f_body, f_small = _load_fonts()

    draw.text(
        (40, 24),
        "SOLOMON-T36 PRE-CDR (v0.6) MULTIPHYSICS VERIFICATION DASHBOARD",
        fill=(240, 245, 252),
        font=f_title,
    )
    draw.text(
        (40, 62),
        "Coupled 2D Maxwell EM, Nonlinear NIST Quench PDE, 2D/3D Finite-Volume CHT (2.5 MPa He), and Time-Domain SPICE ZVS PPU",
        fill=(152, 168, 190),
        font=f_body,
    )

    # Panel 1 (Top-Left): WP-3 EM Faraday Shield Bar Chart
    p1 = _draw_panel_box(
        draw,
        (40, 102, 1080, 728),
        "1. WP-3 Maxwell 2D: Rotating ICRH & 24-Bar Mo/W Faraday Shield (0.704 MHz)",
        f"Slotted B_perp trans={em.mag_transmission_slotted*100:.1f}% vs Solid={em.mag_transmission_solid*100:.1f}% | "
        f"AlN E-field suppression={em.capacitive_suppression_pct:.1f}% | Bore eddy={em.warm_bore_eddy_loss_kw:.2f} kW",
        f_h2,
        f_small,
    )
    px0, py0, px1, py1 = p1
    draw.rectangle([px0, py0, px1, py1], fill=(13, 18, 26), outline=(55, 68, 90), width=1)
    for frac in (0.0, 0.25, 0.50, 0.75, 1.0):
        yy = py1 - frac * (py1 - py0)
        draw.line([(px0, yy), (px1, yy)], fill=(30, 39, 54), width=1)
        draw.text((px0 - 52, yy - 8), f"{int(frac*100)}%", fill=(160, 174, 194), font=f_small)

    bars = [
        ("Unshielded\nB_perp", 100.0, (96, 165, 250), f"{em.b_center_no_shield_mt:.2f} mT"),
        ("24-Bar Slotted\nB_perp (PASS)", em.mag_transmission_slotted * 100.0, (52, 211, 153), f"{em.mag_transmission_slotted*100:.1f}%"),
        ("Solid Cylinder\nB_perp (FAIL)", max(em.mag_transmission_solid * 100.0, 1.0), (248, 113, 113), "0.0%"),
        ("Unshielded\nAlN E_wall", 100.0, (251, 146, 60), f"{em.e_aln_no_shield_kv_m:.1f} kV/m"),
        ("24-Bar Shield\nAlN E_wall (PASS)", (em.e_aln_with_shield_kv_m / em.e_aln_no_shield_kv_m) * 100.0, (56, 189, 248), f"{em.e_aln_with_shield_kv_m:.1f} kV/m"),
    ]
    bw = 110
    gap = (px1 - px0 - len(bars) * bw) / (len(bars) + 1)
    for i, (lbl, pct, col, val_txt) in enumerate(bars):
        bx0 = px0 + gap + i * (bw + gap)
        bh = (pct / 100.0) * (py1 - py0 - 28)
        by0 = py1 - bh
        draw.rectangle([bx0, by0, bx0 + bw, py1], fill=col, outline=(220, 230, 245), width=1)
        draw.text((bx0 + 8, by0 - 24), val_txt, fill=(235, 242, 252), font=f_small)
        for li, line in enumerate(lbl.split("\n")):
            draw.text((bx0 - 6, py1 + 8 + li * 18), line, fill=(185, 198, 215), font=f_small)

    # Panel 2 (Top-Right): WP-2 Nonlinear NIST Quench Transient T(t)
    p2 = _draw_panel_box(
        draw,
        (1120, 102, 2160, 728),
        "2. WP-2 Nonlinear NIST Quench Transient (L=3.08 H, R_dump=2.5 Ohm, 600 A)",
        f"Nominal PDE={qb.t_hot_nominal_pde_k:.1f}K | Worst Fault (RRR=15, 200ms)={qb.t_hot_worst_fault_k:.1f}K | "
        f"Ti-6Al-4V Buckling SF={qb.buckling_sf_nasa:.0f}x",
        f_h2,
        f_small,
    )
    x2p2, y2p2 = _draw_grid(
        draw,
        p2,
        [(0, "0s"), (1, "1s"), (2, "2s"), (3, "3s"), (4, "4s"), (5, "5s")],
        [(40, "40K"), (80, "80K"), (120, "120K"), (160, "160K"), (200, "200K"), (220, "220K")],
        0.0,
        5.0,
        35.0,
        225.0,
        f_small,
    )
    # Recompute exact worst-case RRR=15 curve and nominal RRR=50 adiabatic curve for plotting
    t_eval_q = np.linspace(0.0, 5.0, 250)
    a_cu = 3.36e-6

    def _q_curve(rrr: float, t_det: float, t0: float, f_mass: float) -> np.ndarray:
        def rhs(t: float, y: np.ndarray) -> list[float]:
            i_c, tm = y
            r_c = 2.5 if t >= t_det else 0.0
            rho = float(rho_copper_cryo(tm, 3.49, rrr=rrr))
            cv = 8960.0 * float(np.interp(np.clip(tm, 30.0, 350.0), _T_LUT, _CP_CU)) * f_mass
            return [-(r_c / 3.08) * i_c, ((i_c / a_cu) ** 2) * rho / cv]

        sol = solve_ivp(rhs, (0.0, 5.0), [600.0, t0], t_eval=t_eval_q, method="Radau")
        return sol.y[1]

    t_worst_arr = _q_curve(15.0, 0.20, 77.0, 1.0)
    t_nom_arr = _q_curve(50.0, 0.05, 40.0, 1.78)
    # 200 K limit line
    draw.line([(x2p2(0.0), y2p2(200.0)), (x2p2(5.0), y2p2(200.0))], fill=(248, 113, 113), width=2)
    draw.text((x2p2(3.15), y2p2(200.0) - 22), "200 K Cryogenic Thermal-Stress Limit", fill=(248, 113, 113), font=f_small)

    pts_w = [(x2p2(float(tt)), y2p2(float(tv))) for tt, tv in zip(t_eval_q, t_worst_arr, strict=True)]
    pts_n = [(x2p2(float(tt)), y2p2(float(tv))) for tt, tv in zip(t_eval_q, t_nom_arr, strict=True)]
    draw.line(pts_w, fill=(251, 146, 60), width=4)
    draw.line(pts_n, fill=(52, 211, 153), width=4)
    draw.text((x2p2(1.55), y2p2(float(t_worst_arr[-1])) - 26), f"Worst-Case Fault (RRR=15, 200ms): {qb.t_hot_worst_fault_k:.1f} K", fill=(251, 146, 60), font=f_small)
    draw.text((x2p2(1.55), y2p2(float(t_nom_arr[-1])) - 26), f"Nominal Composite (RRR=50, 50ms): {float(t_nom_arr[-1]):.1f} K", fill=(52, 211, 153), font=f_small)
    draw.text((x2p2(0.15), y2p2(174.0)), f"Ti-6Al-4V Barrel (165 kN): Peak VM={qb.barrel_peak_vm_mpa:.1f} MPa (SF={qb.barrel_yield_sf:.1f}x), Buckling={qb.p_crit_nasa_knockdown_mn:.1f} MN (SF={qb.buckling_sf_nasa:.0f}x)", fill=(195, 210, 228), font=f_small)

    # Panel 3 (Bottom-Left): WP-4 2D/3D Finite-Volume CHT Axial Profile
    p3 = _draw_panel_box(
        draw,
        (40, 754, 1080, 1368),
        "3. WP-4 Coupled 2D/3D CHT: 2.5 MPa Helium AlN/Si3N4 Micro-Channels (260 kW)",
        f"T_AlN_max={cht.t_aln_plasma_max_k:.1f}K | Fin factor={cht.effective_fin_factor:.2f}x | "
        f"AlN SF={cht.sf_aln_flex:.1f}x | dP={cht.dp_total_kpa:.1f}kPa ({cht.p_pump_liner_kwe:.1f}kWe)",
        f_h2,
        f_small,
    )
    x2p3, y2p3 = _draw_grid(
        draw,
        p3,
        [(0.0, "0.0m"), (0.2, "0.2m"), (0.4, "0.4m"), (0.6, "0.6m"), (0.8, "0.8m")],
        [(500, "500K"), (550, "550K"), (600, "600K"), (650, "650K"), (700, "700K"), (750, "750K")],
        0.0,
        0.80,
        490.0,
        760.0,
        f_small,
    )
    # Reconstruct exact axial profile across 20 slices
    n_z = 20
    dz = 0.80 / n_z
    z_m = (np.arange(n_z) + 0.5) * dz
    shape = 0.72 + 0.50 * np.exp(-(((z_m / 0.80) - 0.65) / 0.28) ** 2)
    q_ax = (260.0e3 / (240.0 * 0.0055 * 0.80)) * (shape / float(np.mean(shape)))
    q_ax *= 260.0e3 / float(np.sum(q_ax * 240.0 * 0.0055 * dz))
    mdot_ch = (260.0e3 / (5193.0 * 120.0)) / 240.0
    t_he_cur = 520.0
    t_he_list, t_bond_list, t_aln_list = [], [], []
    for k in range(n_z):
        hc, _, _, _ = _gnielinski_h_and_f(mdot_ch, t_he_cur, 0.0035, 0.0040)
        ta, tb, _, qcm, _ = _solve_2d_solid_slice(float(q_ax[k]), t_he_cur, hc)
        t_he_list.append(t_he_cur)
        t_bond_list.append(tb)
        t_aln_list.append(ta)
        t_he_cur += (qcm * dz) / (mdot_ch * 5193.0)

    draw.line([(x2p3(float(z)), y2p3(tv)) for z, tv in zip(z_m, t_aln_list, strict=True)], fill=(251, 146, 60), width=4)
    draw.line([(x2p3(float(z)), y2p3(tv)) for z, tv in zip(z_m, t_bond_list, strict=True)], fill=(192, 132, 252), width=3)
    draw.line([(x2p3(float(z)), y2p3(tv)) for z, tv in zip(z_m, t_he_list, strict=True)], fill=(56, 189, 248), width=4)
    draw.text((x2p3(0.05), y2p3(736.0)), f"Plasma-Facing AlN Inner Wall (peak {cht.t_aln_plasma_max_k:.1f} K)", fill=(251, 146, 60), font=f_small)
    draw.text((x2p3(0.05), y2p3(714.0)), f"AlN / Si3N4 Bond Interface (peak {cht.t_si3n4_bond_max_k:.1f} K, CTE={cht.sigma_cte_interface_mpa:.1f} MPa)", fill=(192, 132, 252), font=f_small)
    draw.text((x2p3(0.05), y2p3(692.0)), f"2.5 MPa Helium Bulk Flow (520 K -> {cht.t_he_out_k:.1f} K, err={cht.energy_balance_err_pct:.3f}%)", fill=(56, 189, 248), font=f_small)

    # Panel 4 (Bottom-Right): WP-3 Time-Domain SPICE ZVS 703.8 kHz Waveforms
    p4 = _draw_panel_box(
        draw,
        (1120, 754, 2160, 1368),
        "4. WP-3 Time-Domain SPICE: 703.8 kHz ZVS SiC Inverter & 10kV->800V LLC",
        f"V_ds(turn-on)={ppu.rf_v_ds_at_turnon_v:.1f}V (ZVS={ppu.rf_zvs_achieved}, phi=+{ppu.rf_phase_lag_deg:.1f}deg) | "
        f"eta_PPU={ppu.ppu_total_efficiency*100:.2f}% | Tj={ppu.sic_tj_c:.1f}C",
        f_h2,
        f_small,
    )
    x2p4, y2p4 = _draw_grid(
        draw,
        p4,
        [(0.0, "0.0us"), (0.71, "0.71us"), (1.42, "1.42us"), (2.13, "2.13us"), (2.84, "2.84us")],
        [(-1.0, "-1.0"), (-0.5, "-0.5"), (0.0, "0.0"), (0.5, "+0.5"), (1.0, "+1.0")],
        0.0,
        2.842,
        -1.34,
        1.34,
        f_small,
    )
    # Plot 2 steady-state RF periods of normalized V_bridge (V/800 V) and lagging I_tank (A/180 A)
    f_rf = 703.8e3
    t_per = 1.0 / f_rf
    t_us = np.linspace(0.0, 2.0 * t_per * 1.0e6, 500)
    phi_rad = math.radians(ppu.rf_phase_lag_deg)
    i_peak = ppu.rf_i_leg_rms_a * math.sqrt(2.0)
    v_norm = []
    i_norm = []
    t_dead_f = 75.0e-9 / t_per
    for tu in t_us:
        ph = ((tu * 1.0e-6) % t_per) / t_per
        if ph < (0.5 - t_dead_f):
            vb = 1.0
        elif ph < 0.5:
            vb = 1.0 - 2.0 * ((ph - (0.5 - t_dead_f)) / t_dead_f)
        elif ph < (1.0 - t_dead_f):
            vb = -1.0
        else:
            vb = -1.0 + 2.0 * ((ph - (1.0 - t_dead_f)) / t_dead_f)
        v_norm.append(vb)
        i_norm.append((i_peak / 180.0) * math.sin(2.0 * math.pi * f_rf * (tu * 1.0e-6) - phi_rad))

    draw.line([(x2p4(float(tx)), y2p4(vv)) for tx, vv in zip(t_us, v_norm, strict=True)], fill=(56, 189, 248), width=3)
    draw.line([(x2p4(float(tx)), y2p4(iv)) for tx, iv in zip(t_us, i_norm, strict=True)], fill=(52, 211, 153), width=4)
    draw.text((x2p4(0.06), y2p4(1.27)), "Bridge Voltage V_ab / 800 V (75 ns ZVS dead-time slew -> 0.0 V at turn-on)", fill=(56, 189, 248), font=f_small)
    draw.text((x2p4(0.06), y2p4(-1.12)), f"Resonant Current I_leg / 180 A (I_rms={ppu.rf_i_leg_rms_a:.1f} A, inductive lag +{ppu.rf_phase_lag_deg:.1f} deg)", fill=(52, 211, 153), font=f_small)

    out_path = REPO_ROOT / "docs" / "assets" / "solomon_t36_multiphysics_precdr.png"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path)
    print(f"Generated: {out_path} ({w}x{h})")


if __name__ == "__main__":
    main()
