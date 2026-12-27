"""Parametric CAD master envelope & zero-interference verifier for SOLOMON-T200-EM (200 kWe).

All coaxial and structural zone dimensions (in mm) match:
- sim/trl_flight_200kw/solver_t200_buildable.py (T200_COILS M1..M4)
- sim/trl_flight_200kw/solver_t200_structural.py (gimbal CoM, G10 struts, bobbins, flanges)
- cad/t200/solomon_t200_cadquery.py (detailed B-Rep STEP/STL generator)
"""

from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class T200Component:
    name: str
    z_min: float
    z_max: float
    r_in: float
    r_out: float
    material: str
    subsystem: str


T200_COMPONENTS: tuple[T200Component, ...] = (
    # 1. Upstream propellant feed, vaporizer, swirl injector, and W-25Re back-plate
    T200Component("argon_cryo_inlet", -120.0, 10.0, 8.0, 12.0, "316L", "propellant"),
    T200Component("argon_vaporizer", 10.0, 52.0, 12.0, 34.0, "316L-Cu", "propellant"),
    T200Component("swirl_manifold", 52.0, 76.0, 0.0, 72.0, "Ti-6Al-4V", "propellant"),
    T200Component("w25re_backplate", 76.0, 80.0, 0.0, 68.0, "W-25Re", "thermal"),
    # 2. Sintered 4 mm AlN ceramic liner (Helicon -> Choke -> ICRH)
    T200Component("aln_liner_helicon", 80.0, 420.0, 68.0, 72.0, "AlN", "liner"),
    T200Component("aln_liner_choke", 455.0, 665.0, 44.0, 48.0, "AlN", "liner"),
    T200Component("aln_liner_icrh", 705.0, 1100.0, 78.0, 82.0, "AlN", "liner"),
    # 3. Active-metal-brazed Si3N4 0.8 MPa cooling jacket and plenums
    T200Component("jacket_helicon", 80.0, 420.0, 72.0, 78.0, "Si3N4-AMB", "cooling"),
    T200Component("jacket_choke", 455.0, 665.0, 48.0, 54.0, "Si3N4-AMB", "cooling"),
    T200Component("jacket_icrh", 705.0, 1100.0, 82.0, 88.0, "Si3N4-AMB", "cooling"),
    T200Component("coolant_plenum_front", 80.0, 112.0, 78.0, 93.0, "Ti-6Al-4V", "cooling"),
    T200Component("coolant_plenum_rear", 1068.0, 1100.0, 88.0, 102.0, "Ti-6Al-4V", "cooling"),
    # 4. RF antennas and electrically isolated 24-bar Mo/W Faraday shield
    T200Component("helicon_nagoya_antenna", 155.0, 285.0, 80.0, 88.0, "Ag-Cu-Cr-Zr", "rf"),
    T200Component("faraday_ring_up", 712.0, 724.0, 88.0, 92.5, "AlN-Insulator", "rf"),
    T200Component("faraday_shield_24bars", 724.0, 1028.0, 89.0, 91.5, "Mo/W", "rf"),
    T200Component("faraday_ring_dn", 1028.0, 1040.0, 88.0, 92.5, "AlN-Insulator", "rf"),
    T200Component("icrh_phase_a_antenna", 735.0, 1020.0, 93.0, 97.5, "Ag-Cu-Cr-Zr", "rf"),
    T200Component("icrh_phase_b_antenna", 750.0, 1005.0, 99.0, 103.5, "Ag-Cu-Cr-Zr", "rf"),
    # 5. Stepped 300/380 K vacuum cryostat warm bore (+ 0.5 mm Ag/Cu RF liner in ICRH zone)
    T200Component("warm_bore_helicon", 40.0, 430.0, 97.0, 101.0, "Ti-6Al-4V", "cryostat"),
    T200Component("warm_bore_choke", 450.0, 670.0, 84.0, 88.0, "Ti-6Al-4V", "cryostat"),
    T200Component("warm_bore_icrh_agcu", 695.0, 1065.0, 109.5, 110.0, "Ag-OFHC-Cu", "cryostat"),
    T200Component("warm_bore_icrh", 695.0, 1065.0, 110.0, 114.0, "Ti-6Al-4V", "cryostat"),
    T200Component("warm_bore_nozzle", 1090.0, 1340.0, 144.0, 148.0, "Ti-6Al-4V", "cryostat"),
    # 6. Four 45 K 2G HTS REBCO coils (exact T200_COILS) + flanged Ti-6Al-4V bobbins
    T200Component("coil_m1_helicon", 130.0, 310.0, 115.0, 135.0, "HTS-REBCO-Cu", "magnets"),
    T200Component("bobbin_m1_sleeve", 122.0, 318.0, 111.0, 115.0, "Ti-6Al-4V", "magnets"),
    T200Component("coil_m2_choke", 460.0, 660.0, 105.0, 175.0, "HTS-REBCO-Cu", "magnets"),
    T200Component("bobbin_m2_sleeve", 450.0, 670.0, 101.0, 105.0, "Ti-6Al-4V", "magnets"),
    T200Component("coil_m3_icrh", 710.0, 1030.0, 125.0, 165.0, "HTS-REBCO-Cu", "magnets"),
    T200Component("bobbin_m3_sleeve", 700.0, 1040.0, 121.0, 125.0, "Ti-6Al-4V", "magnets"),
    T200Component("coil_m4_nozzle", 1080.0, 1240.0, 160.0, 185.0, "HTS-REBCO-Cu", "magnets"),
    T200Component("bobbin_m4_sleeve", 1072.0, 1248.0, 156.0, 160.0, "Ti-6Al-4V", "magnets"),
    # 7. Inter-coil compression barrels (M2-M3 carries 69.2 kN Lorentz) and axial spacers
    T200Component("ti_spacer_m1_m2", 318.0, 450.0, 138.0, 144.0, "Ti-6Al-4V", "structure"),
    T200Component("ti_barrel_m2_m3", 670.0, 700.0, 175.0, 183.0, "Ti-6Al-4V", "structure"),
    T200Component("ti_spacer_m3_m4", 1040.0, 1072.0, 177.0, 183.0, "Ti-6Al-4V", "structure"),
    # 8. 140 K radiation shield, outer Ti-6Al-4V cryostat (OD 590 mm), flanges, and gimbal ring
    T200Component("shield_140k_mli", 68.0, 1312.0, 248.0, 251.0, "Al-6061-MLI", "cryostat"),
    T200Component("cryostat_outer_shell", 56.0, 1324.0, 290.0, 295.0, "Ti-6Al-4V", "cryostat"),
    T200Component("cryostat_front_flange", 40.0, 56.0, 97.0, 318.0, "Ti-6Al-4V", "cryostat"),
    T200Component("cryostat_rear_flange", 1324.0, 1340.0, 144.0, 318.0, "Ti-6Al-4V", "cryostat"),
    T200Component("gimbal_trunnion_ring", 595.0, 675.0, 295.0, 314.0, "Ti-6Al-4V", "structure"),
)


def check_t200_interferences(tol_mm: float = 1.0e-6) -> list[str]:
    """Return list of any solid radial/axial overlaps between distinct T200 components."""
    allowed_joints = {
        frozenset(("cryostat_front_flange", "warm_bore_helicon")),
        frozenset(("cryostat_rear_flange", "warm_bore_nozzle")),
    }
    collisions: list[str] = []
    n = len(T200_COMPONENTS)
    for i in range(n):
        a = T200_COMPONENTS[i]
        for j in range(i + 1, n):
            b = T200_COMPONENTS[j]
            if frozenset((a.name, b.name)) in allowed_joints:
                continue
            dz = min(a.z_max, b.z_max) - max(a.z_min, b.z_min)
            dr = min(a.r_out, b.r_out) - max(a.r_in, b.r_in)
            if dz > tol_mm and dr > tol_mm:
                collisions.append(
                    f"T200 collision: {a.name} vs {b.name} (dz={dz:.2f} mm, dr={dr:.2f} mm)"
                )
    return collisions


def verify_t200_cad_envelope() -> bool:
    """Verify zero interferences, coil alignment with T200_COILS, and gimbal CoM datum."""
    collisions = check_t200_interferences()
    if collisions:
        for msg in collisions:
            print(msg)
        return False

    shell = next(c for c in T200_COMPONENTS if c.name == "cryostat_outer_shell")
    assert math.isclose(shell.r_out * 2.0, 590.0, abs_tol=1.0e-6)

    gimbal = next(c for c in T200_COMPONENTS if c.name == "gimbal_trunnion_ring")
    assert math.isclose(0.5 * (gimbal.z_min + gimbal.z_max), 635.0, abs_tol=1.0e-6)

    # Exact match against solver_t200_buildable.T200_COILS
    expected_coils = {
        "coil_m1_helicon": (220.0, 180.0, 115.0, 135.0),
        "coil_m2_choke": (560.0, 200.0, 105.0, 175.0),
        "coil_m3_icrh": (870.0, 320.0, 125.0, 165.0),
        "coil_m4_nozzle": (1160.0, 160.0, 160.0, 185.0),
    }
    for name, (zc_e, l_e, r1_e, r2_e) in expected_coils.items():
        c = next(x for x in T200_COMPONENTS if x.name == name)
        assert math.isclose(0.5 * (c.z_min + c.z_max), zc_e, abs_tol=1.0e-6)
        assert math.isclose(c.z_max - c.z_min, l_e, abs_tol=1.0e-6)
        assert math.isclose(c.r_in, r1_e, abs_tol=1.0e-6)
        assert math.isclose(c.r_out, r2_e, abs_tol=1.0e-6)

    # Verify strict electrical separation between ICRH Phase A and Phase B (no radial overlap)
    ph_a = next(c for c in T200_COMPONENTS if c.name == "icrh_phase_a_antenna")
    ph_b = next(c for c in T200_COMPONENTS if c.name == "icrh_phase_b_antenna")
    assert ph_b.r_in - ph_a.r_out >= 1.5

    return True


if __name__ == "__main__":
    ok = verify_t200_cad_envelope()
    print(f"SOLOMON-T200-EM CAD envelope & interference check ({len(T200_COMPONENTS)} zones): {'PASS' if ok else 'FAIL'}")
    raise SystemExit(0 if ok else 1)
