"""openEMS 3D FDTD Model Deck: SOLOMON-T36 Rotating 2-Phase ICRH Antenna & 24-Bar Faraday Shield.

Requires an openEMS + CSXCAD Python installation (https://www.openems.de).
Geometry matches cad/README.md (all coordinates in mm, Z along thruster axis):
  - AlN ceramic liner: z = 1150..1900 mm, r = 115..120 mm (eps_r = 8.9, tan_d = 3e-4)
  - Si3N4 He shroud:   z = 1150..1900 mm, r = 120..126 mm (eps_r = 7.5)
  - 24-bar Mo Faraday: z = 1200..1800 mm, r = 126..128 mm (sigma = 7.7e6 S/m)
  - 2-phase ICRH:      z = 1220..1780 mm, r = 129..143 mm (quadrature 0 / 90 deg at 0.704 MHz)
  - Ag-Cu warm bore:   z = 1170..1920 mm, r = 215 mm (sigma = 5.0e7 S/m)
"""

import math
from pathlib import Path


def build_and_run_openems(sim_dir: Path | None = None) -> None:
    """Build CSXCAD geometry and execute 3D FDTD simulation when openEMS is installed."""
    import CSXCAD  # type: ignore[import-not-found]
    import openEMS  # type: ignore[import-not-found]

    out_dir = sim_dir or (Path(__file__).resolve().parent / "openems_out")
    out_dir.mkdir(parents=True, exist_ok=True)

    f0 = 0.7038e6
    fc = 0.25e6
    fdtd = openEMS.openEMS(NrTS=60000, EndCriteria=1.0e-4)
    fdtd.SetGaussExcite(f0, fc)
    fdtd.SetBoundaryCond(["PML_8", "PML_8", "PML_8", "PML_8", "PML_8", "PML_8"])

    csx = CSXCAD.ContinuousStructure()
    fdtd.SetCSX(csx)
    mesh = csx.GetGrid()
    mesh.SetDeltaUnit(1.0e-3)

    # Cylindrical mesh: r in [0, 230] mm, alpha in [0, 2*pi], z in [1100, 1950] mm
    mesh.SetCoordSystem(1)  # Cylindrical
    mesh.AddLine("r", [0, 30, 65.4, 95, 115, 120, 126, 128, 129, 143, 175, 215, 230])
    mesh.AddLine("a", [k * (2.0 * math.pi / 96.0) for k in range(97)])
    mesh.AddLine("z", [1100, 1150, 1200, 1220, 1350, 1500, 1650, 1780, 1800, 1900, 1950])
    mesh.SmoothMeshLines("r", 4.0, 1.3)
    mesh.SmoothMeshLines("z", 20.0, 1.3)

    # Materials
    aln = csx.AddMaterial("AlN_Liner", epsilon=8.9)
    aln.AddCylindricalShell([0, 0, 1150], [0, 0, 1900], 117.5, 5.0)

    si3n4 = csx.AddMaterial("Si3N4_Shroud", epsilon=7.5)
    si3n4.AddCylindricalShell([0, 0, 1150], [0, 0, 1900], 123.0, 6.0)

    mo = csx.AddConductingSheet("Mo_Faraday_Bars", conductivity=7.7e6, thickness=2.0e-3)
    half_ang = 0.5 * (18.0 / 127.0)
    for k in range(24):
        th = k * (2.0 * math.pi / 24.0)
        mo.AddBox([127.0, th - half_ang, 1200.0], [127.0, th + half_ang, 1800.0])

    bore = csx.AddConductingSheet("AgCu_WarmBore", conductivity=5.0e7, thickness=0.5e-3)
    bore.AddCylindricalShell([0, 0, 1170], [0, 0, 1920], 215.0, 0.5)

    # 2-phase orthogonal ICRH saddle antenna ports (0 deg and 90 deg quadrature)
    cu = csx.AddMetal("ICRH_AgCu_Straps")
    half_s = 0.5 * (28.0 / 136.0)
    for deg in (0.0, 90.0, 180.0, 270.0):
        th = math.radians(deg)
        cu.AddBox([129.0, th - half_s, 1220.0], [143.0, th + half_s, 1780.0])

    # Field dump at ICRH midplane z = 1500 mm
    dump = csx.AddDump("H_field_midplane", dump_type=11, frequency=[f0])
    dump.AddBox([0.0, 0.0, 1500.0], [215.0, 2.0 * math.pi, 1500.0])

    csx.Write2XML(str(out_dir / "solomon_t36_icrh_faraday.xml"))
    fdtd.Run(str(out_dir), cleanup=True)


if __name__ == "__main__":
    build_and_run_openems()
