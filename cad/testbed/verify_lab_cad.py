"""Parametric CAD envelope and zero-interference verifier for SOLOMON-T36-LAB (3 kW testbed)."""

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class LabPart:
    name: str
    z_min: float
    z_max: float
    r_in: float
    r_out: float
    material: str


LAB_PARTS: tuple[LabPart, ...] = (
    LabPart("argon_swagelok_feed", -40.0, 24.0, 4.0, 8.0, "316L"),
    LabPart("iso_k250_mount_flange", 0.0, 16.0, 8.0, 145.0, "316L"),
    LabPart("rear_cu_backplate", 24.0, 40.0, 0.0, 30.0, "OFHC-Cu"),
    LabPart("quartz_plasma_tube", 40.0, 460.0, 30.0, 33.0, "Fused-Quartz"),
    LabPart("helicon_nagoya_antenna", 40.0, 160.0, 35.0, 39.0, "OFHC-Cu"),
    LabPart("g10_bobbin_sleeve", 36.0, 440.0, 41.0, 44.0, "G10-FR4"),
    LabPart("coil_l1_helicon", 40.0, 150.0, 48.0, 72.0, "OFHC-Cu-10AWG"),
    LabPart("coil_l2_choke", 185.0, 265.0, 45.0, 95.0, "OFHC-Cu-10AWG"),
    LabPart("coil_l3_beach", 305.0, 405.0, 52.0, 88.0, "OFHC-Cu-10AWG"),
    LabPart("outer_al_shroud", 16.0, 440.0, 106.0, 110.0, "Al-6061-T6"),
)


def check_lab_interferences(tol_mm: float = 1.0e-6) -> list[str]:
    """Return list of any solid radial/axial overlaps between benchtop components."""
    collisions: list[str] = []
    n = len(LAB_PARTS)
    for i in range(n):
        a = LAB_PARTS[i]
        for j in range(i + 1, n):
            b = LAB_PARTS[j]
            z_ov = min(a.z_max, b.z_max) - max(a.z_min, b.z_min)
            r_ov = min(a.r_out, b.r_out) - max(a.r_in, b.r_in)
            if z_ov > tol_mm and r_ov > tol_mm:
                collisions.append(f"Lab collision: {a.name} vs {b.name} (dz={z_ov:.2f}, dr={r_ov:.2f})")
    return collisions


def verify_lab_cad_envelope() -> bool:
    """Verify zero collisions and exact alignment with solver_lab_3kw coil coordinates."""
    collisions = check_lab_interferences()
    if collisions:
        for msg in collisions:
            print(msg)
        return False

    expected = {"coil_l1_helicon": 95.0, "coil_l2_choke": 225.0, "coil_l3_beach": 355.0}
    for name, zc_exp in expected.items():
        part = next(p for p in LAB_PARTS if p.name == name)
        assert math.isclose(0.5 * (part.z_min + part.z_max), zc_exp, abs_tol=1.0e-6)
    return True


if __name__ == "__main__":
    ok = verify_lab_cad_envelope()
    print(f"SOLOMON-T36-LAB CAD check ({len(LAB_PARTS)} parts): {'PASS' if ok else 'FAIL'}")
    raise SystemExit(0 if ok else 1)
