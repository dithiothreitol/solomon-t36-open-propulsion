"""Parametric CadQuery 3D assembly generator for the 3 kW SOLOMON-T36-LAB university testbed.

Run via uv + CadQuery:
    python -m uv run --python 3.12 --with cadquery cad/testbed/solomon_lab_3kw_cadquery.py
"""

from pathlib import Path

import cadquery as cq

OUT_DIR = Path(__file__).resolve().parent / "exports"


def _tube(r_in: float, r_out: float, z0: float, z1: float) -> cq.Workplane:
    wp = cq.Workplane("XY").workplane(offset=z0).circle(r_out)
    if r_in > 0.0:
        wp = wp.circle(r_in)
    return wp.extrude(z1 - z0)


def build_lab_assembly(cutaway: bool = False) -> cq.Assembly:
    """Build 360-degree or 270-degree cutaway CadQuery assembly for SOLOMON-T36-LAB."""
    assy = cq.Assembly(name="SOLOMON_T36_LAB_Cutaway" if cutaway else "SOLOMON_T36_LAB_Full")
    cut_box = (
        cq.Workplane("XY").workplane(offset=-80.0).rect(200.0, 200.0, centered=False).extrude(620.0)
    )

    def add(name: str, shape: cq.Workplane, rgba: tuple[float, float, float, float], clip: bool = True) -> None:
        if cutaway and clip:
            shape = shape.cut(cut_box)
        assy.add(shape, name=name, color=cq.Color(*rgba))

    add("argon_swagelok_feed", _tube(4.0, 8.0, -40.0, 24.0), (0.72, 0.75, 0.78, 1.0), clip=False)
    add("iso_k250_mount_flange", _tube(8.0, 145.0, 0.0, 16.0), (0.62, 0.65, 0.70, 1.0))
    add("rear_cu_backplate", _tube(0.0, 30.0, 24.0, 40.0), (0.84, 0.52, 0.28, 1.0))
    add("quartz_plasma_tube", _tube(30.0, 33.0, 40.0, 460.0), (0.86, 0.92, 0.96, 0.65))

    # Nagoya-III 13.56 MHz Helicon copper saddle antenna (z=40..160 mm, r=35..39 mm)
    hel = _tube(35.0, 39.0, 40.0, 52.0).union(_tube(35.0, 39.0, 148.0, 160.0))
    for deg in (0.0, 180.0):
        strap = (
            cq.Workplane("XY")
            .workplane(offset=40.0)
            .transformed(rotate=(0.0, 0.0, deg))
            .center(37.0, 0.0)
            .rect(4.0, 12.0)
            .extrude(120.0)
        )
        hel = hel.union(strap)
    add("helicon_nagoya_antenna", hel, (0.90, 0.60, 0.34, 1.0))

    # G10 non-magnetic bobbin sleeve and three water-cooled copper coils
    add("g10_bobbin_sleeve", _tube(41.0, 44.0, 36.0, 440.0), (0.45, 0.58, 0.42, 1.0))
    add("coil_l1_helicon", _tube(48.0, 72.0, 40.0, 150.0), (0.82, 0.48, 0.20, 1.0))
    add("coil_l2_choke", _tube(45.0, 95.0, 185.0, 265.0), (0.82, 0.48, 0.20, 1.0))
    add("coil_l3_beach", _tube(52.0, 88.0, 305.0, 405.0), (0.82, 0.48, 0.20, 1.0))

    # Outer Al-6061 shroud
    add("outer_al_shroud", _tube(106.0, 110.0, 16.0, 440.0), (0.34, 0.38, 0.44, 1.0))
    return assy


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    full = build_lab_assembly(cutaway=False)
    full_step = OUT_DIR / "solomon_lab_3kw_full.step"
    full_stl = OUT_DIR / "solomon_lab_3kw_full.stl"
    full.export(str(full_step))
    cq.exporters.export(full.toCompound(), str(full_stl), tolerance=0.3, angularTolerance=0.2)
    print(f"Exported: {full_step} ({full_step.stat().st_size / 1024:.1f} KB)")
    print(f"Exported: {full_stl} ({full_stl.stat().st_size / 1024:.1f} KB)")

    cut = build_lab_assembly(cutaway=True)
    cut_step = OUT_DIR / "solomon_lab_3kw_cutaway.step"
    cut_stl = OUT_DIR / "solomon_lab_3kw_cutaway.stl"
    cut.export(str(cut_step))
    cq.exporters.export(cut.toCompound(), str(cut_stl), tolerance=0.3, angularTolerance=0.2)
    print(f"Exported: {cut_step} ({cut_step.stat().st_size / 1024:.1f} KB)")
    print(f"Exported: {cut_stl} ({cut_stl.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
