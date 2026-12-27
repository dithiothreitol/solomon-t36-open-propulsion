"""High-Detail Parametric 3D B-Rep CAD Builder for SOLOMON-T200-EM (200 kWe Flight Thruster).

Exports real OpenCASCADE B-Rep STEP AP214 assemblies, watertight STL meshes, and a
self-contained interactive browser 3D viewer (HTML/WebGL) with layer toggles.

Run via uv with CadQuery (Python 3.12):
    python -m uv run --python 3.12 --with cadquery cad/t200/solomon_t200_cadquery.py
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import cadquery as cq

OUT_DIR = Path(__file__).resolve().parent / "exports"
VIEWER_PATH = Path(__file__).resolve().parent / "viewer_t200_3d.html"


def make_tube(r_in: float, r_out: float, z0: float, z1: float) -> cq.Workplane:
    """Create a coaxial hollow or solid cylinder along Z."""
    wp = cq.Workplane("XY").workplane(offset=z0).circle(r_out)
    if r_in > 0.0:
        wp = wp.circle(r_in)
    return wp.extrude(z1 - z0)


def make_conical_transition(
    r_in0: float, r_out0: float, z0: float, r_in1: float, r_out1: float, z1: float
) -> cq.Workplane:
    """Create a revolved conical annular wall connecting two axial stations."""
    pts = [(r_in0, z0), (r_out0, z0), (r_out1, z1), (r_in1, z1), (r_in0, z0)]
    return cq.Workplane("XZ").polyline(pts).close().revolve(360.0, (0, 0, 0), (0, 1, 0))


def make_flanged_bobbin(
    r_in: float, r_sleeve_out: float, r_flange_out: float, z0: float, z1: float, t_flange: float
) -> cq.Workplane:
    """Create a machined 45 K Ti-6Al-4V coil bobbin with inner sleeve and both radial end-flanges."""
    sleeve = make_tube(r_in, r_sleeve_out, z0, z1)
    f_up = make_tube(r_in, r_flange_out, z0, z0 + t_flange)
    f_dn = make_tube(r_in, r_flange_out, z1 - t_flange, z1)
    return sleeve.union(f_up).union(f_dn)


def make_bolted_flange(
    r_in: float, r_out: float, z0: float, z1: float, r_bolt: float, n_bolts: int = 24, d_hole: float = 11.0
) -> cq.Workplane:
    """Create a cryostat vacuum end-flange with circular bolt-hole pattern and Helicoflex seal groove."""
    flange = make_tube(r_in, r_out, z0, z1)
    # Subtract 24x M10 clearance holes
    hole_pts = [
        (r_bolt * math.cos(2.0 * math.pi * k / n_bolts), r_bolt * math.sin(2.0 * math.pi * k / n_bolts))
        for k in range(n_bolts)
    ]
    holes = (
        cq.Workplane("XY")
        .workplane(offset=z0 - 1.0)
        .pushPoints(hole_pts)
        .circle(0.5 * d_hole)
        .extrude((z1 - z0) + 2.0)
    )
    return flange.cut(holes)


def make_bolt_ring(
    r_bolt: float, z_head: float, n_bolts: int = 24, head_r: float = 8.0, head_h: float = 10.0
) -> cq.Workplane:
    """Create ring of M10 socket-head cap screw heads on a vacuum flange."""
    pts = [
        (r_bolt * math.cos(2.0 * math.pi * k / n_bolts), r_bolt * math.sin(2.0 * math.pi * k / n_bolts))
        for k in range(n_bolts)
    ]
    return cq.Workplane("XY").workplane(offset=z_head).pushPoints(pts).circle(head_r).extrude(head_h)


def make_strut_cylinder(p0: tuple[float, float, float], p1: tuple[float, float, float], r_out: float, r_in: float) -> cq.Workplane:
    """Create an oriented hollow tubular strut between 3D points p0 and p1."""
    dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
    length = math.sqrt(dx * dx + dy * dy + dz * dz)
    ux, uy, uz = dx / length, dy / length, dz / length
    plane = cq.Plane(origin=p0, normal=(ux, uy, uz))
    return cq.Workplane(plane).circle(r_out).circle(r_in).extrude(length)


def build_solomon_t200_assembly(
    cutaway: bool = False,
) -> tuple[cq.Assembly, list[tuple[str, str, cq.Workplane, tuple[float, float, float]]]]:
    """Build detailed 360-deg or 270-deg quarter-cutaway B-Rep assembly for SOLOMON-T200-EM."""
    assy = cq.Assembly(name="SOLOMON_T200_EM_Cutaway" if cutaway else "SOLOMON_T200_EM_Full")
    parts_record: list[tuple[str, str, cq.Workplane, tuple[float, float, float]]] = []

    cut_box = (
        cq.Workplane("XY")
        .workplane(offset=-300.0)
        .rect(500.0, 500.0, centered=False)
        .extrude(1900.0)
    )

    def add_part(
        name: str,
        group: str,
        shape: cq.Workplane,
        rgb: tuple[float, float, float],
        clip: bool = True,
    ) -> None:
        if cutaway and clip:
            shape = shape.cut(cut_box)
        assy.add(shape, name=name, color=cq.Color(rgb[0], rgb[1], rgb[2], 1.0))
        parts_record.append((name, group, shape, rgb))

    # 1. Upstream Propellant Feed, Vaporizer, Swirl Injector, and W-25Re Back-Plate
    add_part("argon_cryo_inlet", "Propellant & Liner", make_tube(8.0, 12.0, -120.0, 10.0), (0.68, 0.72, 0.76), clip=False)
    add_part("argon_vaporizer", "Propellant & Liner", make_tube(12.0, 34.0, 10.0, 52.0), (0.76, 0.56, 0.36), clip=False)
    add_part("swirl_manifold_ti", "Propellant & Liner", make_tube(0.0, 72.0, 52.0, 76.0), (0.46, 0.50, 0.56))
    add_part("w25re_backplate", "Propellant & Liner", make_tube(0.0, 68.0, 76.0, 80.0), (0.26, 0.28, 0.33))

    # 2. Sintered 4 mm AlN Ceramic Liner (continuous with conical transitions)
    aln = (
        make_tube(68.0, 72.0, 80.0, 420.0)
        .union(make_conical_transition(68.0, 72.0, 420.0, 44.0, 48.0, 455.0))
        .union(make_tube(44.0, 48.0, 455.0, 665.0))
        .union(make_conical_transition(44.0, 48.0, 665.0, 78.0, 82.0, 705.0))
        .union(make_tube(78.0, 82.0, 705.0, 1100.0))
    )
    add_part("aln_ceramic_liner", "Propellant & Liner", aln, (0.90, 0.91, 0.93))

    # 3. Active-Metal-Brazed Si3N4 0.8 MPa Cooling Jacket & Distribution Plenums
    jacket = (
        make_tube(72.0, 78.0, 80.0, 420.0)
        .union(make_conical_transition(72.0, 78.0, 420.0, 48.0, 54.0, 455.0))
        .union(make_tube(48.0, 54.0, 455.0, 665.0))
        .union(make_conical_transition(48.0, 54.0, 665.0, 82.0, 88.0, 705.0))
        .union(make_tube(82.0, 88.0, 705.0, 1100.0))
        .union(make_tube(78.0, 93.0, 80.0, 112.0))
        .union(make_tube(88.0, 102.0, 1068.0, 1100.0))
    )
    add_part("si3n4_amb_cooling_jacket", "Propellant & Liner", jacket, (0.34, 0.54, 0.68))

    # 4. Helicon Nagoya-III Double-Saddle Antenna (1.36 MHz)
    hel_ant = make_tube(80.0, 88.0, 155.0, 171.0).union(make_tube(80.0, 88.0, 269.0, 285.0))
    for deg in (0.0, 180.0):
        strap = (
            cq.Workplane("XY")
            .workplane(offset=155.0)
            .transformed(rotate=(0.0, 0.0, deg))
            .center(84.0, 0.0)
            .rect(8.0, 18.0)
            .extrude(130.0)
        )
        hel_ant = hel_ant.union(strap)
    add_part("helicon_nagoya_antenna", "RF & Faraday", hel_ant, (0.88, 0.72, 0.44))

    # 5. 24-Bar Floating Mo/W Faraday Shield + AlN Ceramic Mounting Insulator Rings
    f_rings = make_tube(88.0, 92.5, 712.0, 724.0).union(make_tube(88.0, 92.5, 1028.0, 1040.0))
    add_part("faraday_aln_insulator_rings", "RF & Faraday", f_rings, (0.86, 0.86, 0.80))

    faraday = None
    for k in range(24):
        bar = (
            cq.Workplane("XY")
            .workplane(offset=724.0)
            .transformed(rotate=(0.0, 0.0, k * 15.0))
            .center(90.25, 0.0)
            .rect(2.5, 11.0)
            .extrude(304.0)
        )
        faraday = bar if faraday is None else faraday.union(bar)
    assert faraday is not None
    add_part("faraday_shield_24bars_mow", "RF & Faraday", faraday, (0.28, 0.32, 0.38))

    # 6. Electrically Isolated 2-Phase Orthogonal ICRH Saddle Antennas (ZERO Inter-Phase Short!)
    # Phase A (0/180 deg): inner radial layer r = 93..97.5 mm
    icrh_a = make_tube(93.0, 97.5, 735.0, 747.0).union(make_tube(93.0, 97.5, 1008.0, 1020.0))
    for deg in (0.0, 180.0):
        strap = (
            cq.Workplane("XY")
            .workplane(offset=735.0)
            .transformed(rotate=(0.0, 0.0, deg))
            .center(95.25, 0.0)
            .rect(4.5, 20.0)
            .extrude(285.0)
        )
        icrh_a = icrh_a.union(strap)
    add_part("icrh_phase_a_saddle", "RF & Faraday", icrh_a, (0.92, 0.62, 0.34))

    # Phase B (90/270 deg): outer radial layer r = 99..103.5 mm (axially offset end rings)
    icrh_b = make_tube(99.0, 103.5, 750.0, 762.0).union(make_tube(99.0, 103.5, 993.0, 1005.0))
    for deg in (90.0, 270.0):
        strap = (
            cq.Workplane("XY")
            .workplane(offset=750.0)
            .transformed(rotate=(0.0, 0.0, deg))
            .center(101.25, 0.0)
            .rect(4.5, 20.0)
            .extrude(255.0)
        )
        icrh_b = icrh_b.union(strap)
    add_part("icrh_phase_b_saddle", "RF & Faraday", icrh_b, (0.76, 0.48, 0.24))

    # 7. Four 45 K 2G HTS REBCO Coils + Machined Flanged Ti-6Al-4V Bobbins
    coils_data = (
        ("m1_helicon", 115.0, 135.0, 130.0, 310.0, 111.0, 145.0, 8.0),
        ("m2_choke", 105.0, 175.0, 460.0, 660.0, 101.0, 185.0, 10.0),
        ("m3_icrh", 125.0, 165.0, 710.0, 1030.0, 121.0, 185.0, 10.0),
        ("m4_nozzle", 160.0, 185.0, 1080.0, 1240.0, 156.0, 193.0, 8.0),
    )
    bobbins_all = None
    for cname, r1, r2, z0, z1, r_bin, r_bfl, t_fl in coils_data:
        add_part(f"coil_{cname}_rebco", "45 K HTS Magnet", make_tube(r1, r2, z0, z1), (0.85, 0.48, 0.16))
        bob = make_flanged_bobbin(r_bin, r1, r_bfl, z0 - t_fl, z1 + t_fl, t_fl)
        bobbins_all = bob if bobbins_all is None else bobbins_all.union(bob)

    # Inter-coil compression barrel (M2-M3 carries 69.2 kN) & spacers + 12x M10 A286 Tie-Rods
    assert bobbins_all is not None
    bobbins_all = (
        bobbins_all.union(make_tube(138.0, 144.0, 318.0, 450.0))
        .union(make_tube(175.0, 183.0, 670.0, 700.0))
        .union(make_tube(177.0, 183.0, 1040.0, 1072.0))
        .union(make_tube(183.0, 197.0, 675.0, 695.0))  # Cold-mass suspension mounting collar
    )
    add_part("ti64_45k_bobbins_and_barrels", "45 K HTS Magnet", bobbins_all, (0.58, 0.64, 0.72))

    # 12x M10 A286 axial tie-rods at R = 190 mm spanning M2 through M4 cold cartridge
    tie_pts = [
        (190.0 * math.cos(2.0 * math.pi * k / 12.0), 190.0 * math.sin(2.0 * math.pi * k / 12.0))
        for k in range(12)
    ]
    tie_rods = cq.Workplane("XY").workplane(offset=450.0).pushPoints(tie_pts).circle(5.0).extrude(798.0)
    add_part("a286_axial_tie_rods_12x", "45 K HTS Magnet", tie_rods, (0.78, 0.80, 0.84))

    # 8. 6x Angled G10-FR4 Cryogenic Suspension Struts (OD 28 / ID 23 mm, V-truss)
    # Seat flush against inner cryostat wall (R_in = 290 mm) with zero protrusion outside vacuum shell
    struts_all = None
    for k in range(3):
        ang_base = math.radians(k * 120.0 + 30.0)
        ang_up = ang_base + math.radians(28.0)
        ang_dn = ang_base - math.radians(28.0)
        p_cold = (197.0 * math.cos(ang_base), 197.0 * math.sin(ang_base), 685.0)
        p_warm_up = (283.0 * math.cos(ang_up), 283.0 * math.sin(ang_up), 515.0)
        p_warm_dn = (283.0 * math.cos(ang_dn), 283.0 * math.sin(ang_dn), 855.0)
        s1 = make_strut_cylinder(p_cold, p_warm_up, 14.0, 11.5)
        s2 = make_strut_cylinder(p_cold, p_warm_dn, 14.0, 11.5)
        pair = s1.union(s2)
        struts_all = pair if struts_all is None else struts_all.union(pair)
    assert struts_all is not None
    struts_all = struts_all.intersect(make_tube(190.0, 289.8, 450.0, 920.0))
    add_part("g10_cryo_suspension_struts_6x", "Cryostat & Shield", struts_all, (0.28, 0.68, 0.36))

    # 9. Stepped 300/380 K Vacuum Warm Bore (+ 0.5 mm Ag-Cu RF Shield) & 140 K Radiation Shield
    warm_bore = (
        make_tube(97.0, 101.0, 40.0, 430.0)
        .union(make_conical_transition(97.0, 101.0, 430.0, 84.0, 88.0, 450.0))
        .union(make_tube(84.0, 88.0, 450.0, 670.0))
        .union(make_conical_transition(84.0, 88.0, 670.0, 110.0, 114.0, 695.0))
        .union(make_tube(110.0, 114.0, 695.0, 1065.0))
        .union(make_conical_transition(110.0, 114.0, 1065.0, 144.0, 148.0, 1090.0))
        .union(make_tube(144.0, 148.0, 1090.0, 1340.0))
    )
    add_part("cryostat_warm_bore_ti64", "Cryostat & Shield", warm_bore, (0.50, 0.54, 0.58))
    add_part("warm_bore_icrh_ag_cu_liner", "RF & Faraday", make_tube(109.0, 110.0, 695.0, 1065.0), (0.93, 0.82, 0.62))
    add_part("thermal_shield_140k_mli", "Cryostat & Shield", make_tube(248.0, 251.0, 68.0, 1312.0), (0.90, 0.74, 0.24))

    # 10. Outer Ti-6Al-4V Cryostat Vessel (OD 590 mm) + 24-Bolt Vacuum End-Flanges + Fasteners
    front_flange = make_bolted_flange(97.0, 318.0, 40.0, 56.0, r_bolt=306.0, n_bolts=24)
    rear_flange = make_bolted_flange(144.0, 318.0, 1324.0, 1340.0, r_bolt=306.0, n_bolts=24)
    outer_cryo = make_tube(290.0, 295.0, 56.0, 1324.0).union(front_flange).union(rear_flange)
    # Add 2 radial RF coaxial feedthrough ports on outer shell at z = 880 mm (180 deg, 270 deg)
    for deg in (180.0, 270.0):
        ang = math.radians(deg)
        port = make_strut_cylinder(
            (292.0 * math.cos(ang), 292.0 * math.sin(ang), 880.0),
            (338.0 * math.cos(ang), 338.0 * math.sin(ang), 880.0),
            24.0,
            16.0,
        )
        outer_cryo = outer_cryo.union(port)
    add_part("cryostat_outer_vessel_and_flanges", "Outer Structure & Gimbal", outer_cryo, (0.24, 0.28, 0.34))

    bolts_all = make_bolt_ring(306.0, 30.0, n_bolts=24).union(make_bolt_ring(306.0, 1340.0, n_bolts=24))
    add_part("flange_bolts_a286_48x", "Outer Structure & Gimbal", bolts_all, (0.80, 0.82, 0.86))

    # 11. 4-Point Ti-6Al-4V Gimbal Trunnion Ring at z_CoM = 635 mm (+ 4 trunnion pins & bosses)
    gimbal = make_tube(295.0, 314.0, 595.0, 675.0)
    for deg in (0.0, 90.0, 180.0, 270.0):
        ang = math.radians(deg)
        boss = make_strut_cylinder(
            (305.0 * math.cos(ang), 305.0 * math.sin(ang), 635.0),
            (334.0 * math.cos(ang), 334.0 * math.sin(ang), 635.0),
            26.0,
            11.0,
        )
        pin = make_strut_cylinder(
            (314.0 * math.cos(ang), 314.0 * math.sin(ang), 635.0),
            (362.0 * math.cos(ang), 362.0 * math.sin(ang), 635.0),
            11.0,
            0.0,
        )
        gimbal = gimbal.union(boss).union(pin)
    add_part("gimbal_trunnion_ring_4pt", "Outer Structure & Gimbal", gimbal, (0.44, 0.49, 0.56), clip=False)

    # 12. 3x External TRL 9 Air Liquide LPTC-NG Pulse-Tube Cryocoolers (120 deg apart on front flange)
    coolers_all = None
    for k in range(3):
        ang = math.radians(k * 120.0 + 180.0)
        cx, cy = 200.0 * math.cos(ang), 200.0 * math.sin(ang)
        body = cq.Workplane("XY").workplane(offset=-175.0).center(cx, cy).circle(46.0).extrude(215.0)
        collar = cq.Workplane("XY").workplane(offset=20.0).center(cx, cy).circle(58.0).extrude(20.0)
        unit = body.union(collar)
        coolers_all = unit if coolers_all is None else coolers_all.union(unit)
    assert coolers_all is not None
    add_part("cryocoolers_lptc_ng_3x", "Cryocoolers", coolers_all, (0.30, 0.44, 0.62), clip=False)

    return assy, parts_record


def export_interactive_viewer(
    parts_record: list[tuple[str, str, cq.Workplane, tuple[float, float, float]]],
) -> Path:
    """Export self-contained interactive WebGL/Canvas 3D browser viewer from tessellated B-Rep."""
    mesh_payload: list[dict[str, object]] = []
    for name, group, wp, rgb in parts_record:
        solid = wp.val()
        verts, tris = solid.tessellate(1.8)
        # Round coordinates to 0.1 mm for compact JSON size
        v_flat = [round(coord, 1) for v in verts for coord in (v.x, v.y, v.z)]
        i_flat = [int(idx) for tri in tris for idx in tri]
        mesh_payload.append(
            {
                "name": name,
                "group": group,
                "color": [round(c, 3) for c in rgb],
                "v": v_flat,
                "i": i_flat,
            }
        )

    data_json = json.dumps(mesh_payload, separators=(",", ":"))
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
<title>SOLOMON-T200-EM Interactive 3D CAD Viewer (200 kWe)</title>
<meta name="description" content="Interactive 270-degree B-Rep 3D cutaway of SOLOMON-T200-EM (200 kWe TRL 5-9 electrodeless argon magnetoplasma thruster). Open-source CERN-OHL-P v2 CAD.">
<meta property="og:title" content="SOLOMON-T200-EM: Interactive 3D CAD Cutaway (200 kWe Argon Plasma Thruster)">
<meta property="og:description" content="Explore the 39-zone B-Rep 3D CAD assembly in your browser: 45 K HTS REBCO coils, 24-bar Mo/W Faraday shield, isolated 2-phase ICRH, and 6-strut G10 suspension.">
<meta property="og:type" content="website">
<meta property="og:url" content="https://dithiothreitol.github.io/solomon-t36-open-propulsion/">
<meta property="og:image" content="https://dithiothreitol.github.io/solomon-t36-open-propulsion/social_preview.png">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="SOLOMON-T200-EM Interactive 3D CAD Cutaway (200 kWe)">
<meta name="twitter:description" content="Open-source 3D B-Rep CAD viewer for a TRL 5-9 flight-buildable 200 kWe electrodeless argon magnetoplasma thruster.">
<meta name="twitter:image" content="https://dithiothreitol.github.io/solomon-t36-open-propulsion/social_preview.png">
<style>
  html, body {{ margin: 0; padding: 0; height: 100%; overflow: hidden; background: radial-gradient(circle at 55% 45%, #16233d 0%, #090f1d 100%); color: #e2e8f0; font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; }}
  #ui {{ position: fixed; top: 14px; left: 14px; z-index: 10; background: rgba(15, 23, 42, 0.90); border: 1px solid #334155; border-radius: 12px; padding: 14px 16px; width: 286px; max-width: calc(100vw - 28px); backdrop-filter: blur(8px); box-shadow: 0 12px 32px rgba(0, 0, 0, 0.45); }}
  .head-row {{ display: flex; justify-content: space-between; align-items: center; gap: 8px; }}
  h1 {{ margin: 0 0 3px 0; font-size: 15px; color: #f8fafc; letter-spacing: 0.2px; }}
  .badge {{ font-size: 10.5px; font-weight: 600; background: #0ea5e9; color: #082f49; padding: 2px 7px; border-radius: 999px; white-space: nowrap; }}
  p {{ margin: 0 0 10px 0; font-size: 12px; color: #94a3b8; line-height: 1.45; }}
  label {{ display: flex; align-items: center; gap: 8px; font-size: 12.5px; margin: 5px 0; cursor: pointer; user-select: none; }}
  .controls {{ display: flex; gap: 6px; margin-top: 10px; }}
  button {{ flex: 1; background: #1e293b; color: #e2e8f0; border: 1px solid #475569; border-radius: 7px; padding: 6px 8px; font-size: 11.5px; font-weight: 600; cursor: pointer; transition: background 0.15s; }}
  button:hover {{ background: #334155; }}
  button.active {{ background: #0284c7; border-color: #38bdf8; color: #ffffff; }}
  .links {{ display: grid; grid-template-columns: 1fr 1fr; gap: 6px; margin-top: 10px; padding-top: 10px; border-top: 1px solid #1e293b; }}
  .links a {{ text-align: center; text-decoration: none; font-size: 11.5px; font-weight: 600; color: #bae6fd; background: rgba(14, 165, 233, 0.12); border: 1px solid rgba(56, 189, 248, 0.35); border-radius: 7px; padding: 5px 6px; transition: background 0.15s; }}
  .links a:hover {{ background: rgba(14, 165, 233, 0.25); color: #ffffff; }}
  .hint {{ margin-top: 9px; font-size: 11px; color: #94a3b8; text-align: center; }}
  #toggle-ui {{ display: none; position: fixed; top: 12px; right: 12px; z-index: 12; width: auto; flex: none; padding: 7px 11px; background: rgba(15, 23, 42, 0.92); }}
  @media (max-width: 640px) {{
    #toggle-ui {{ display: block; }}
    #ui.collapsed #panel-body {{ display: none; }}
    #ui {{ width: 248px; padding: 11px 13px; }}
  }}
  canvas {{ display: block; width: 100vw; height: 100vh; touch-action: none; cursor: grab; }}
  canvas:active {{ cursor: grabbing; }}
</style>
</head>
<body>
<button id="toggle-ui" type="button">Menu</button>
<div id="ui">
  <div class="head-row">
    <h1>SOLOMON-T200-EM</h1>
    <span class="badge">200 kWe | v1.5</span>
  </div>
  <p>Interactive 270-deg B-Rep 3D Cutaway<br>OD 590 mm | L 1525 mm | 300.0 kg | NASA VF-5</p>
  <div id="panel-body">
    <div id="layers"></div>
    <div class="controls">
      <button id="btn-spin" class="active" type="button">Auto-Orbit: ON</button>
      <button id="btn-reset" type="button">Reset View</button>
    </div>
    <div class="links">
      <a href="https://github.com/dithiothreitol/solomon-t36-open-propulsion" target="_blank" rel="noopener">GitHub Repo</a>
      <a href="https://github.com/dithiothreitol/solomon-t36-open-propulsion/releases/tag/v1.5.0" target="_blank" rel="noopener">STEP / STL v1.5</a>
      <a href="https://colab.research.google.com/github/dithiothreitol/solomon-t36-open-propulsion/blob/main/sim/python/notebooks/solomon_t36_verification.ipynb" target="_blank" rel="noopener">Google Colab</a>
      <a href="t200_sheet1.png" target="_blank" rel="noopener">ISO Blueprint</a>
    </div>
    <div class="hint">Drag / Touch: orbit | Scroll / Pinch: zoom | Double-click: reset</div>
  </div>
</div>
<canvas id="gl"></canvas>
<script>
const PARTS = {data_json};
const canvas = document.getElementById("gl");
const gl = canvas.getContext("webgl", {{ antialias: true, alpha: true }});
if (!gl) {{ document.body.innerHTML = "<p style='padding:24px'>WebGL unavailable in this browser.</p>"; }}

const vsSrc = `
attribute vec3 aPos;
attribute vec3 aNor;
uniform mat4 uMVP;
uniform mat3 uNMat;
varying vec3 vNor;
void main() {{
  gl_Position = uMVP * vec4(aPos, 1.0);
  vNor = normalize(uNMat * aNor);
}}`;
const fsSrc = `
precision mediump float;
uniform vec3 uCol;
varying vec3 vNor;
void main() {{
  vec3 n = normalize(gl_FrontFacing ? vNor : -vNor);
  vec3 l1 = normalize(vec3(0.55, 0.72, 0.42));
  vec3 l2 = normalize(vec3(-0.60, -0.30, 0.55));
  float d1 = max(dot(n, l1), 0.0);
  float d2 = max(dot(n, l2), 0.0) * 0.36;
  float diff = 0.25 + 0.66 * d1 + d2;
  float spec = pow(max(dot(n, normalize(l1 + vec3(0.0, 0.0, 1.0))), 0.0), 26.0);
  vec3 col = uCol * diff + vec3(0.14) * spec;
  gl_FragColor = vec4(col, 1.0);
}}`;

function compile(type, src) {{
  const s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s); return s;
}}
const prog = gl.createProgram();
gl.attachShader(prog, compile(gl.VERTEX_SHADER, vsSrc));
gl.attachShader(prog, compile(gl.FRAGMENT_SHADER, fsSrc));
gl.linkProgram(prog);
gl.useProgram(prog);

const locPos = gl.getAttribLocation(prog, "aPos");
const locNor = gl.getAttribLocation(prog, "aNor");
const locMVP = gl.getUniformLocation(prog, "uMVP");
const locNMat = gl.getUniformLocation(prog, "uNMat");
const locCol = gl.getUniformLocation(prog, "uCol");

const groupVis = {{}};
const buffers = PARTS.map(p => {{
  groupVis[p.group] = true;
  const v = p.v, idx = p.i;
  const nTri = idx.length / 3;
  const pos = new Float32Array(nTri * 9);
  const nor = new Float32Array(nTri * 9);
  for (let t = 0; t < nTri; t++) {{
    const i0 = idx[t*3]*3, i1 = idx[t*3+1]*3, i2 = idx[t*3+2]*3;
    const x0=v[i0], y0=v[i0+1], z0=v[i0+2]-635.0;
    const x1=v[i1], y1=v[i1+1], z1=v[i1+2]-635.0;
    const x2=v[i2], y2=v[i2+1], z2=v[i2+2]-635.0;
    const ux=x1-x0, uy=y1-y0, uz=z1-z0;
    const vx=x2-x0, vy=y2-y0, vz=z2-z0;
    let nx=uy*vz-uz*vy, ny=uz*vx-ux*vz, nz=ux*vy-uy*vx;
    const nl = Math.hypot(nx, ny, nz) || 1.0;
    nx/=nl; ny/=nl; nz/=nl;
    const o = t*9;
    pos[o]=x0; pos[o+1]=y0; pos[o+2]=z0;
    pos[o+3]=x1; pos[o+4]=y1; pos[o+5]=z1;
    pos[o+6]=x2; pos[o+7]=y2; pos[o+8]=z2;
    for (let k=0; k<9; k+=3) {{ nor[o+k]=nx; nor[o+k+1]=ny; nor[o+k+2]=nz; }}
  }}
  const pb = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, pb); gl.bufferData(gl.ARRAY_BUFFER, pos, gl.STATIC_DRAW);
  const nb = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, nb); gl.bufferData(gl.ARRAY_BUFFER, nor, gl.STATIC_DRAW);
  return {{ name: p.name, group: p.group, color: p.color, pb, nb, count: nTri * 3 }};
}});

const layersDiv = document.getElementById("layers");
Object.keys(groupVis).forEach(g => {{
  const lbl = document.createElement("label");
  const cb = document.createElement("input");
  cb.type = "checkbox"; cb.checked = true;
  cb.onchange = () => {{ groupVis[g] = cb.checked; draw(); }};
  lbl.appendChild(cb); lbl.appendChild(document.createTextNode(g));
  layersDiv.appendChild(lbl);
}});

let yaw = -0.78, pitch = 0.38, dist = 1950.0, dragging = false, lx = 0, ly = 0, pinchDist = 0;
let autoSpin = true;
const btnSpin = document.getElementById("btn-spin");
const btnReset = document.getElementById("btn-reset");
const uiPanel = document.getElementById("ui");
const toggleBtn = document.getElementById("toggle-ui");

function setAutoSpin(val) {{
  autoSpin = val;
  btnSpin.textContent = autoSpin ? "Auto-Orbit: ON" : "Auto-Orbit: OFF";
  btnSpin.classList.toggle("active", autoSpin);
}}
btnSpin.onclick = () => setAutoSpin(!autoSpin);
btnReset.onclick = () => {{ yaw = -0.78; pitch = 0.38; dist = 1950.0; draw(); }};
toggleBtn.onclick = () => uiPanel.classList.toggle("collapsed");

canvas.onmousedown = e => {{ dragging = true; setAutoSpin(false); lx = e.clientX; ly = e.clientY; }};
window.onmouseup = () => dragging = false;
window.onmousemove = e => {{
  if (!dragging) return;
  yaw += (e.clientX - lx) * 0.008;
  pitch = Math.max(-1.45, Math.min(1.45, pitch + (e.clientY - ly) * 0.008));
  lx = e.clientX; ly = e.clientY; draw();
}};
canvas.onwheel = e => {{ e.preventDefault(); dist = Math.max(600, Math.min(4200, dist * (1 + e.deltaY * 0.001))); draw(); }};
canvas.ondblclick = () => {{ yaw = -0.78; pitch = 0.38; dist = 1950.0; draw(); }};

canvas.addEventListener("touchstart", e => {{
  setAutoSpin(false);
  if (e.touches.length === 1) {{
    dragging = true; lx = e.touches[0].clientX; ly = e.touches[0].clientY;
  }} else if (e.touches.length === 2) {{
    dragging = false;
    pinchDist = Math.hypot(e.touches[0].clientX - e.touches[1].clientX, e.touches[0].clientY - e.touches[1].clientY);
  }}
}}, {{ passive: true }});
canvas.addEventListener("touchmove", e => {{
  e.preventDefault();
  if (e.touches.length === 1 && dragging) {{
    yaw += (e.touches[0].clientX - lx) * 0.009;
    pitch = Math.max(-1.45, Math.min(1.45, pitch + (e.touches[0].clientY - ly) * 0.009));
    lx = e.touches[0].clientX; ly = e.touches[0].clientY; draw();
  }} else if (e.touches.length === 2) {{
    const nd = Math.hypot(e.touches[0].clientX - e.touches[1].clientX, e.touches[0].clientY - e.touches[1].clientY);
    if (pinchDist > 0) {{ dist = Math.max(600, Math.min(4200, dist * (pinchDist / nd))); draw(); }}
    pinchDist = nd;
  }}
}}, {{ passive: false }});
canvas.addEventListener("touchend", () => {{ dragging = false; pinchDist = 0; }});

function mul4(a, b) {{
  const r = new Float32Array(16);
  for (let c=0; c<4; c++) for (let row=0; row<4; row++)
    r[c*4+row] = a[0*4+row]*b[c*4+0] + a[1*4+row]*b[c*4+1] + a[2*4+row]*b[c*4+2] + a[3*4+row]*b[c*4+3];
  return r;
}}

function draw() {{
  const w = canvas.width = window.innerWidth * devicePixelRatio;
  const h = canvas.height = window.innerHeight * devicePixelRatio;
  gl.viewport(0, 0, w, h);
  gl.clearColor(0.0, 0.0, 0.0, 0.0);
  gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
  gl.enable(gl.DEPTH_TEST);

  const f = 1.0 / Math.tan(0.42);
  const asp = w / h, near = 50.0, far = 9000.0;
  const proj = new Float32Array([f/asp,0,0,0, 0,f,0,0, 0,0,(far+near)/(near-far),-1, 0,0,(2*far*near)/(near-far),0]);
  const cy = Math.cos(yaw), sy = Math.sin(yaw), cp = Math.cos(pitch), sp = Math.sin(pitch);
  const rotY = new Float32Array([cy,0,-sy,0, 0,1,0,0, sy,0,cy,0, 0,0,0,1]);
  const rotX = new Float32Array([1,0,0,0, 0,cp,sp,0, 0,-sp,cp,0, 0,0,0,1]);
  const trans = new Float32Array([1,0,0,0, 0,1,0,0, 0,0,1,0, 0,0,-dist,1]);
  const mv = mul4(trans, mul4(rotX, rotY));
  const mvp = mul4(proj, mv);
  const nmat = new Float32Array([mv[0],mv[1],mv[2], mv[4],mv[5],mv[6], mv[8],mv[9],mv[10]]);

  gl.uniformMatrix4fv(locMVP, false, mvp);
  gl.uniformMatrix3fv(locNMat, false, nmat);
  gl.enableVertexAttribArray(locPos);
  gl.enableVertexAttribArray(locNor);
  for (const b of buffers) {{
    if (!groupVis[b.group]) continue;
    gl.uniform3fv(locCol, b.color);
    gl.bindBuffer(gl.ARRAY_BUFFER, b.pb); gl.vertexAttribPointer(locPos, 3, gl.FLOAT, false, 0, 0);
    gl.bindBuffer(gl.ARRAY_BUFFER, b.nb); gl.vertexAttribPointer(locNor, 3, gl.FLOAT, false, 0, 0);
    gl.drawArrays(gl.TRIANGLES, 0, b.count);
  }}
}}

let lastTs = performance.now();
function tick(now) {{
  const dt = Math.min(0.05, (now - lastTs) / 1000.0);
  lastTs = now;
  if (autoSpin) {{
    yaw += dt * 0.28;
    draw();
  }}
  requestAnimationFrame(tick);
}}
window.onresize = draw;
draw();
requestAnimationFrame(tick);
</script>
</body>
</html>
"""
    VIEWER_PATH.write_text(html, encoding="utf-8")
    return VIEWER_PATH


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    full_assy, _ = build_solomon_t200_assembly(cutaway=False)
    cut_assy, cut_parts = build_solomon_t200_assembly(cutaway=True)

    full_step = OUT_DIR / "solomon_t200_em_full.step"
    cut_step = OUT_DIR / "solomon_t200_em_cutaway.step"
    full_stl = OUT_DIR / "solomon_t200_em_full.stl"
    cut_stl = OUT_DIR / "solomon_t200_em_cutaway.stl"

    full_assy.save(str(full_step))
    cut_assy.save(str(cut_step))
    cq.exporters.export(full_assy.toCompound(), str(full_stl), tolerance=0.25, angularTolerance=0.2)
    cq.exporters.export(cut_assy.toCompound(), str(cut_stl), tolerance=0.25, angularTolerance=0.2)
    viewer = export_interactive_viewer(cut_parts)

    for p in (full_step, cut_step, full_stl, cut_stl, viewer):
        print(f"Exported: {p.relative_to(Path(__file__).resolve().parents[2])} ({p.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
