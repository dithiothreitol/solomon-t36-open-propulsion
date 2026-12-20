"""Master parametric CAD specification and interference verifier for SOLOMON-T36."""

from dataclasses import dataclass
import math


@dataclass(frozen=True)
class AnnularComponent:
    """Coaxial cylindrical/annular CAD component (all lengths in mm)."""

    name: str
    z_min: float
    z_max: float
    r_in: float
    r_out: float
    material: str
    subsystem: str


# Master envelope matching cad/README.md and sim/stage1..stage6
COMPONENTS: tuple[AnnularComponent, ...] = (
    # Upstream propellant manifold and W-25Re back-plate
    AnnularComponent("argon_inlet_pipe", -120.0, 110.0, 14.0, 20.0, "316L", "propellant"),
    AnnularComponent("nak_manifold_housing", 110.0, 146.0, 0.0, 155.0, "Ti-6Al-4V", "thermal"),
    AnnularComponent("w25re_backplate", 146.0, 150.0, 0.0, 150.0, "W-25Re", "thermal"),
    # Sintered AlN ceramic plasma liner (5 mm wall)
    AnnularComponent("aln_liner_helicon", 150.0, 750.0, 150.0, 155.0, "AlN", "liner"),
    AnnularComponent("aln_liner_choke", 750.0, 1150.0, 80.0, 85.0, "AlN", "liner"),
    AnnularComponent("aln_liner_icrh", 1150.0, 1900.0, 115.0, 120.0, "AlN", "liner"),
    # Bonded Si3N4 pressurized 2.5 MPa helium micro-channel jacket (+6 mm radial)
    AnnularComponent("he_shroud_helicon", 150.0, 750.0, 155.0, 161.0, "Si3N4", "cooling"),
    AnnularComponent("he_shroud_choke", 750.0, 1150.0, 85.0, 91.0, "Si3N4", "cooling"),
    AnnularComponent("he_shroud_icrh", 1150.0, 1900.0, 120.0, 126.0, "Si3N4", "cooling"),
    # RF antennas and slotted Faraday shield
    AnnularComponent("helicon_antenna", 280.0, 420.0, 162.0, 174.0, "Ag-Cu-Cr-Zr", "rf"),
    AnnularComponent("faraday_shield_24bars", 1200.0, 1800.0, 126.0, 128.0, "Mo/W", "rf"),
    AnnularComponent("icrh_2phase_antenna", 1220.0, 1780.0, 129.0, 143.0, "Ag-Cu-Cr-Zr", "rf"),
    # Stepped cryostat warm bore (380 K; 0.5 mm Ag/Cu RF liner in ICRH zone at R=215 mm)
    AnnularComponent("warm_bore_helicon", 40.0, 730.0, 195.0, 200.0, "Ti-6Al-4V", "cryostat"),
    AnnularComponent("warm_bore_choke", 730.0, 1170.0, 145.0, 150.0, "Ti-6Al-4V", "cryostat"),
    AnnularComponent("warm_bore_icrh_agcu", 1170.0, 1920.0, 214.5, 215.0, "Ag-OFHC-Cu", "cryostat"),
    AnnularComponent("warm_bore_icrh", 1170.0, 1920.0, 215.0, 220.0, "Ti-6Al-4V", "cryostat"),
    AnnularComponent("warm_bore_nozzle", 1920.0, 2320.0, 305.0, 310.0, "Ti-6Al-4V", "cryostat"),
    # 40 K HTS REBCO 600 A series solenoid coils
    AnnularComponent("coil_c1_helicon", 70.0, 630.0, 220.0, 240.0, "HTS-REBCO-Cu", "magnets"),
    AnnularComponent("coil_c2_choke", 790.0, 1110.0, 180.0, 235.0, "HTS-REBCO-Cu", "magnets"),
    AnnularComponent("coil_c3_icrh", 1240.0, 1800.0, 230.0, 260.0, "HTS-REBCO-Cu", "magnets"),
    AnnularComponent("coil_c4_nozzle", 2000.0, 2240.0, 340.0, 365.0, "HTS-REBCO-Cu", "magnets"),
    # Inter-coil Ti-6Al-4V 40 K compression barrel (bracing C2-C3 148 kN axial load)
    AnnularComponent("ti_compression_barrel", 1110.0, 1240.0, 228.0, 234.0, "Ti-6Al-4V", "magnets"),
    # 120 K thermal radiation shield and outer Ti/CFRP cryostat shell (OD 920 mm)
    AnnularComponent("shield_120k_outer", 60.0, 2300.0, 395.0, 398.0, "Al-6061-MLI", "cryostat"),
    AnnularComponent("cryostat_outer_shell", 40.0, 2320.0, 452.0, 460.0, "Ti-CFRP", "cryostat"),
    AnnularComponent("cryostat_front_flange", 40.0, 60.0, 195.0, 460.0, "Ti-6Al-4V", "cryostat"),
    AnnularComponent("cryostat_rear_flange", 2300.0, 2320.0, 305.0, 460.0, "Ti-6Al-4V", "cryostat"),
)


def check_interferences(tol_mm: float = 1.0e-6) -> list[str]:
    """Return list of any radial/axial solid overlaps between distinct components."""
    # Allowed flange joints at z=40..60 and z=2300..2320 where flanges meet cylindrical walls
    allowed_pairs = {
        frozenset(("cryostat_front_flange", "warm_bore_helicon")),
        frozenset(("cryostat_front_flange", "cryostat_outer_shell")),
        frozenset(("cryostat_rear_flange", "warm_bore_nozzle")),
        frozenset(("cryostat_rear_flange", "cryostat_outer_shell")),
    }
    collisions: list[str] = []
    n = len(COMPONENTS)
    for i in range(n):
        a = COMPONENTS[i]
        for j in range(i + 1, n):
            b = COMPONENTS[j]
            if frozenset((a.name, b.name)) in allowed_pairs:
                continue
            z_overlap = min(a.z_max, b.z_max) - max(a.z_min, b.z_min)
            r_overlap = min(a.r_out, b.r_out) - max(a.r_in, b.r_in)
            if z_overlap > tol_mm and r_overlap > tol_mm:
                collisions.append(
                    f"Collision: {a.name} vs {b.name} "
                    f"(dz={z_overlap:.2f} mm, dr={r_overlap:.2f} mm)"
                )
    return collisions


def verify_cad_envelope() -> bool:
    """Verify master envelope bounds, clearances, and zero solid interferences."""
    collisions = check_interferences()
    if collisions:
        for msg in collisions:
            print(msg)
        return False

    # Verify outer cryostat OD = 920 mm and active cryostat length = 2280 mm
    shell = next(c for c in COMPONENTS if c.name == "cryostat_outer_shell")
    assert math.isclose(shell.r_out * 2.0, 920.0, abs_tol=1.0e-6)
    assert math.isclose(shell.z_max - shell.z_min, 2280.0, abs_tol=1.0e-6)

    # Verify coil centers match Stage 1 & Stage 2 physics scripts
    expected_centers = {
        "coil_c1_helicon": 350.0,
        "coil_c2_choke": 950.0,
        "coil_c3_icrh": 1520.0,
        "coil_c4_nozzle": 2120.0,
    }
    for name, zc_exp in expected_centers.items():
        c = next(comp for comp in COMPONENTS if comp.name == name)
        assert math.isclose(0.5 * (c.z_min + c.z_max), zc_exp, abs_tol=1.0e-6)

    return True


if __name__ == "__main__":
    ok = verify_cad_envelope()
    print(f"CAD envelope & interference check ({len(COMPONENTS)} parts): {'PASS' if ok else 'FAIL'}")
    raise SystemExit(0 if ok else 1)
