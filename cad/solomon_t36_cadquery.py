"""Parametric 3D CadQuery assembly builder for SOLOMON-T36 (exports STEP and STL).

Run with CadQuery (Python 3.12 recommended):
    python -m uv run --python 3.12 --with cadquery cad/solomon_t36_cadquery.py
"""

import math
from pathlib import Path

import cadquery as cq

OUT_DIR = Path(__file__).resolve().parent / "exports"


def make_tube(r_in: float, r_out: float, z0: float, z1: float) -> cq.Workplane:
    """Create a coaxial hollow cylinder (or solid cylinder if r_in == 0) along Z."""
    length = z1 - z0
    wp = cq.Workplane("XY").workplane(offset=z0).circle(r_out)
    if r_in > 0.0:
        wp = wp.circle(r_in)
    return wp.extrude(length)


def make_conical_transition(
    r_in0: float, r_out0: float, z0: float, r_in1: float, r_out1: float, z1: float
) -> cq.Workplane:
    """Create a revolved conical annular transition between two axial stations."""
    pts = [
        (r_in0, z0),
        (r_out0, z0),
        (r_out1, z1),
        (r_in1, z1),
        (r_in0, z0),
    ]
    return cq.Workplane("XZ").polyline(pts).close().revolve(360.0, (0, 0, 0), (0, 1, 0))


def build_solomon_t36_assembly(cutaway: bool = False) -> cq.Assembly:
    """Build the full 360-degree or 270-degree quarter-cutaway SOLOMON-T36 assembly."""
    assy = cq.Assembly(name="SOLOMON_T36_Cutaway" if cutaway else "SOLOMON_T36_Full")

    # 90-degree cutaway block (removes +X, +Y quadrant when cutaway=True)
    cut_box = (
        cq.Workplane("XY")
        .workplane(offset=-350.0)
        .rect(600.0, 600.0, centered=False)
        .extrude(3000.0)
    )

    def add_part(name: str, shape: cq.Workplane, rgba: tuple[float, float, float, float], clip: bool = True) -> None:
        if cutaway and clip:
            shape = shape.cut(cut_box)
        assy.add(shape, name=name, color=cq.Color(*rgba))

    # 1. Upstream propellant inlet, NaK-78 rear manifold, and W-25Re back-plate
    add_part("argon_inlet_pipe", make_tube(14.0, 20.0, -140.0, 110.0), (0.65, 0.68, 0.72, 1.0))
    add_part("nak_manifold_housing", make_tube(0.0, 155.0, 110.0, 146.0), (0.45, 0.48, 0.52, 1.0))
    add_part("w25re_backplate", make_tube(0.0, 150.0, 146.0, 150.0), (0.28, 0.30, 0.34, 1.0))

    # 2. Sintered AlN ceramic liner (Helicon -> Choke -> ICRH)
    aln = (
        make_tube(150.0, 155.0, 150.0, 735.0)
        .union(make_conical_transition(150.0, 155.0, 735.0, 80.0, 85.0, 775.0))
        .union(make_tube(80.0, 85.0, 775.0, 1135.0))
        .union(make_conical_transition(80.0, 85.0, 1135.0, 115.0, 120.0, 1175.0))
        .union(make_tube(115.0, 120.0, 1175.0, 1900.0))
    )
    add_part("aln_ceramic_liner", aln, (0.86, 0.88, 0.90, 1.0))

    # 3. Bonded Si3N4 2.5 MPa helium micro-channel cooling jacket
    shroud = (
        make_tube(155.0, 161.0, 150.0, 735.0)
        .union(make_conical_transition(155.0, 161.0, 735.0, 85.0, 91.0, 775.0))
        .union(make_tube(85.0, 91.0, 775.0, 1135.0))
        .union(make_conical_transition(85.0, 91.0, 1135.0, 120.0, 126.0, 1175.0))
        .union(make_tube(120.0, 126.0, 1175.0, 1900.0))
    )
    add_part("si3n4_he_cooling_shroud", shroud, (0.42, 0.56, 0.66, 1.0))

    # 4. Helicon double-saddle Nagoya-III antenna (z=280..420 mm, r=162..174 mm)
    hel_ring_up = make_tube(162.0, 174.0, 280.0, 300.0)
    hel_ring_dn = make_tube(162.0, 174.0, 400.0, 420.0)
    hel_ant = hel_ring_up.union(hel_ring_dn)
    for deg in (0.0, 180.0):
        rad = math.radians(deg)
        cx, cy = 168.0 * math.cos(rad), 168.0 * math.sin(rad)
        strap = (
            cq.Workplane("XY")
            .workplane(offset=280.0)
            .center(cx, cy)
            .rect(12.0, 24.0)
            .extrude(140.0)
        )
        hel_ant = hel_ant.union(strap)
    add_part("helicon_antenna_ag_cu", hel_ant, (0.85, 0.72, 0.52, 1.0))

    # 5. Slotted Mo/W Faraday shield (24 axial bars, z=1200..1800 mm, r=126..128 mm)
    faraday = None
    for k in range(24):
        deg = k * 15.0
        bar = (
            cq.Workplane("XY")
            .workplane(offset=1200.0)
            .transformed(rotate=(0.0, 0.0, deg))
            .center(127.0, 0.0)
            .rect(2.0, 10.0)
            .extrude(600.0)
        )
        faraday = bar if faraday is None else faraday.union(bar)
    assert faraday is not None
    add_part("faraday_shield_24bars", faraday, (0.36, 0.38, 0.42, 1.0))

    # 6. Rotating 2-phase orthogonal ICRH saddle antennas (electrically isolated radial layers)
    # Phase A (0/180 deg): r=129..135 mm, end rings z=1220..1234 and 1766..1780 mm
    icrh_a = make_tube(129.0, 135.0, 1220.0, 1234.0).union(
        make_tube(129.0, 135.0, 1766.0, 1780.0)
    )
    for deg in (0.0, 180.0):
        strap = (
            cq.Workplane("XY")
            .workplane(offset=1220.0)
            .transformed(rotate=(0.0, 0.0, deg))
            .center(132.0, 0.0)
            .rect(6.0, 28.0)
            .extrude(560.0)
        )
        icrh_a = icrh_a.union(strap)
    add_part("icrh_phase_a_antenna_ag_cu", icrh_a, (0.88, 0.64, 0.40, 1.0))

    # Phase B (90/270 deg): r=137..143 mm, axially offset end rings z=1238..1252 and 1748..1762 mm
    icrh_b = make_tube(137.0, 143.0, 1238.0, 1252.0).union(
        make_tube(137.0, 143.0, 1748.0, 1762.0)
    )
    for deg in (90.0, 270.0):
        strap = (
            cq.Workplane("XY")
            .workplane(offset=1238.0)
            .transformed(rotate=(0.0, 0.0, deg))
            .center(140.0, 0.0)
            .rect(6.0, 28.0)
            .extrude(524.0)
        )
        icrh_b = icrh_b.union(strap)
    add_part("icrh_phase_b_antenna_ag_cu", icrh_b, (0.76, 0.54, 0.34, 1.0))

    # 7. Four 600 A 40 K HTS REBCO superconducting solenoid coils (C1..C4)
    coil_specs = (
        ("coil_c1_helicon", 220.0, 240.0, 70.0, 630.0),
        ("coil_c2_choke", 180.0, 235.0, 790.0, 1110.0),
        ("coil_c3_icrh", 230.0, 260.0, 1240.0, 1800.0),
        ("coil_c4_nozzle", 340.0, 365.0, 2000.0, 2240.0),
    )
    for name, r1, r2, z0, z1 in coil_specs:
        add_part(name, make_tube(r1, r2, z0, z1), (0.82, 0.52, 0.22, 1.0))

    # 8. Inter-coil Ti-6Al-4V 40 K compression barrel (bracing C2 against C3)
    barrel = make_tube(228.0, 234.0, 1110.0, 1240.0)
    add_part("ti_compression_barrel_40k", barrel, (0.58, 0.62, 0.68, 1.0))

    # 9. Stepped 380 K cryostat inner warm bore (+ 0.5 mm Ag/Cu RF eddy liner around ICRH)
    warm_bore = (
        make_tube(195.0, 200.0, 40.0, 720.0)
        .union(make_conical_transition(195.0, 200.0, 720.0, 145.0, 150.0, 750.0))
        .union(make_tube(145.0, 150.0, 750.0, 1155.0))
        .union(make_conical_transition(145.0, 150.0, 1155.0, 215.0, 220.0, 1185.0))
        .union(make_tube(215.0, 220.0, 1185.0, 1915.0))
        .union(make_conical_transition(215.0, 220.0, 1915.0, 305.0, 310.0, 1975.0))
        .union(make_tube(305.0, 310.0, 1975.0, 2320.0))
    )
    add_part("cryostat_warm_bore_380k", warm_bore, (0.52, 0.55, 0.58, 1.0))
    add_part(
        "warm_bore_icrh_ag_cu_shield",
        make_tube(214.0, 215.0, 1185.0, 1915.0),
        (0.92, 0.80, 0.58, 1.0),
    )

    # 10. 120 K thermal radiation shield with MLI
    add_part("thermal_shield_120k", make_tube(395.0, 398.0, 65.0, 2295.0), (0.88, 0.76, 0.34, 1.0))

    # 11. Outer Ti-6Al-4V / CFRP cryostat vacuum shell (OD 920 mm) and end flanges
    outer_cryo = (
        make_tube(452.0, 460.0, 40.0, 2320.0)
        .union(make_tube(195.0, 460.0, 40.0, 60.0))
        .union(make_tube(305.0, 460.0, 2300.0, 2320.0))
    )
    add_part("cryostat_outer_vessel", outer_cryo, (0.24, 0.27, 0.31, 1.0))

    # 12. Twin external pulse-tube cryocoolers on upstream flange (kept intact in cutaway)
    for idx, deg in enumerate((150.0, 210.0), start=1):
        rad = math.radians(deg)
        cx, cy = 325.0 * math.cos(rad), 325.0 * math.sin(rad)
        cooler = (
            cq.Workplane("XY")
            .workplane(offset=-240.0)
            .center(cx, cy)
            .circle(68.0)
            .extrude(280.0)
        )
        add_part(f"pulse_tube_cryocooler_{idx}", cooler, (0.64, 0.68, 0.72, 1.0), clip=False)

    return assy


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    full_assy = build_solomon_t36_assembly(cutaway=False)
    full_step = OUT_DIR / "solomon_t36_assembly.step"
    full_stl = OUT_DIR / "solomon_t36_full.stl"
    full_assy.export(str(full_step))
    cq.exporters.export(full_assy.toCompound(), str(full_stl), tolerance=0.5, angularTolerance=0.2)
    print(f"Exported: {full_step} ({full_step.stat().st_size / 1024:.1f} KB)")
    print(f"Exported: {full_stl} ({full_stl.stat().st_size / 1024:.1f} KB)")

    cut_assy = build_solomon_t36_assembly(cutaway=True)
    cut_step = OUT_DIR / "solomon_t36_cutaway.step"
    cut_stl = OUT_DIR / "solomon_t36_cutaway.stl"
    cut_assy.export(str(cut_step))
    cq.exporters.export(cut_assy.toCompound(), str(cut_stl), tolerance=0.5, angularTolerance=0.2)
    print(f"Exported: {cut_step} ({cut_step.stat().st_size / 1024:.1f} KB)")
    print(f"Exported: {cut_stl} ({cut_stl.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
