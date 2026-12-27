"""openEMS 3D FDTD Model Deck: SOLOMON-T36 Rotating 2-Phase ICRH Antenna & 24-Bar Faraday Shield.

Requires an openEMS + CSXCAD Python installation (https://www.openems.de).
Geometry matches cad/README.md (all coordinates in mm, Z along thruster axis):
  - AlN ceramic liner: z = 1150..1900 mm, r = 115..120 mm (eps_r = 8.9, tan_d = 3e-4)
  - Si3N4 He shroud:   z = 1150..1900 mm, r = 120..126 mm (eps_r = 7.5)
  - 24-bar Mo Faraday: z = 1200..1800 mm, r = 126..128 mm (sigma = 7.7e6 S/m)
  - 2-phase ICRH:      z = 1220..1780 mm, r = 129..143 mm (quadrature 0 / 90 deg at 0.7038 MHz)
  - Ag-Cu warm bore:   z = 1170..1920 mm, r = 215 mm (sigma = 5.0e7 S/m)

Excitation:
  Uses four 50-Ohm cylindrical lumped feed ports (0, 90, 180, 270 deg) at z = 1500 mm.
  To synthesize a pure rotating m=+1 circularly polarized wave in time-domain FDTD, run two
  orthogonal excitations (Phase A: 0/+1, 180/-1; Phase B: 90/+1, 270/-1) and superpose
  H_rot(f0) = H_A(f0) + 1j * H_B(f0) in frequency domain.
"""

from __future__ import annotations

import math
from pathlib import Path


def build_and_run_openems(phase: str = "A", sim_dir: Path | None = None) -> None:
    """Build CSXCAD geometry with active lumped ports and run 3D FDTD when openEMS is installed."""
    import CSXCAD  # type: ignore[import-not-found]
    import openEMS  # type: ignore[import-not-found]

    if phase not in ("A", "B"):
        raise ValueError("phase must be 'A' (0/180 deg) or 'B' (90/270 deg)")

    out_dir = sim_dir or (Path(__file__).resolve().parent / f"openems_out_phase_{phase}")
    out_dir.mkdir(parents=True, exist_ok=True)

    f0 = 0.7038e6
    fc = 0.25e6
    fdtd = openEMS.openEMS(NrTS=80000, EndCriteria=1.0e-4)
    fdtd.SetGaussExcite(f0, fc)
    # Cylindrical coordinate boundary conditions: (r_min=PMC, r_max=PML, a_min/a_max=PBC, z_min/z_max=PML)
    fdtd.SetBoundaryCond(["PMC", "PML_8", "PBC", "PBC", "PML_8", "PML_8"])

    csx = CSXCAD.ContinuousStructure()
    fdtd.SetCSX(csx)
    mesh = csx.GetGrid()
    mesh.SetDeltaUnit(1.0e-3)

    # Cylindrical mesh: r in [0, 230] mm, alpha in [0, 2*pi], z in [1100, 1950] mm
    mesh.SetCoordSystem(1)  # Cylindrical
    mesh.AddLine("r", [0, 30, 65.4, 95, 115, 120, 126, 128, 129, 136, 143, 175, 215, 230])
    mesh.AddLine("a", [k * (2.0 * math.pi / 96.0) for k in range(97)])
    mesh.AddLine("z", [1100, 1150, 1200, 1220, 1350, 1490, 1510, 1650, 1780, 1800, 1900, 1950])
    mesh.SmoothMeshLines("r", 4.0, 1.3)
    mesh.SmoothMeshLines("z", 20.0, 1.3)

    # Ceramic liner and pressurized helium shroud
    aln = csx.AddMaterial("AlN_Liner", epsilon=8.9)
    aln.AddCylindricalShell([0, 0, 1150], [0, 0, 1900], 117.5, 5.0)

    si3n4 = csx.AddMaterial("Si3N4_Shroud", epsilon=7.5)
    si3n4.AddCylindricalShell([0, 0, 1150], [0, 0, 1900], 123.0, 6.0)

    # 24 electrically floating Mo/W Faraday shield bars (18 mm width, 15.2 mm slots)
    mo = csx.AddConductingSheet("Mo_Faraday_Bars", conductivity=7.7e6, thickness=2.0e-3)
    half_ang = 0.5 * (18.0 / 127.0)
    for k in range(24):
        th = k * (2.0 * math.pi / 24.0)
        mo.AddBox([127.0, th - half_ang, 1200.0], [127.0, th + half_ang, 1800.0])

    # 0.5 mm Ag-plated OFHC copper RF eddy liner on 380 K cryostat warm bore
    bore = csx.AddConductingSheet("AgCu_WarmBore", conductivity=5.0e7, thickness=0.5e-3)
    bore.AddCylindricalShell([0, 0, 1170], [0, 0, 1920], 215.0, 0.5)

    # 2-phase orthogonal ICRH saddle straps split at z = 1490..1510 mm for active lumped ports
    # Electrically isolated phases: Phase A (0/180 deg) on inner layer r=129..135 mm with end rings
    # at z=1220..1234 and 1766..1780 mm; Phase B (90/270 deg) on outer layer r=137..143 mm with
    # axially offset end rings at z=1238..1252 and 1748..1762 mm (zero inter-phase short-circuit).
    cu_a = csx.AddMetal("ICRH_PhaseA_AgCu")
    cu_b = csx.AddMetal("ICRH_PhaseB_AgCu")
    half_s = 0.5 * (28.0 / 136.0)
    for deg in (0.0, 180.0):
        th = math.radians(deg)
        cu_a.AddBox([129.0, th - half_s, 1220.0], [135.0, th + half_s, 1490.0])
        cu_a.AddBox([129.0, th - half_s, 1510.0], [135.0, th + half_s, 1780.0])
    cu_a.AddCylindricalShell([0, 0, 1220], [0, 0, 1234], 132.0, 6.0)
    cu_a.AddCylindricalShell([0, 0, 1766], [0, 0, 1780], 132.0, 6.0)

    for deg in (90.0, 270.0):
        th = math.radians(deg)
        cu_b.AddBox([137.0, th - half_s, 1238.0], [143.0, th + half_s, 1490.0])
        cu_b.AddBox([137.0, th - half_s, 1510.0], [143.0, th + half_s, 1762.0])
    cu_b.AddCylindricalShell([0, 0, 1238], [0, 0, 1252], 140.0, 6.0)
    cu_b.AddCylindricalShell([0, 0, 1748], [0, 0, 1762], 140.0, 6.0)

    # Active 50-Ohm lumped feed ports along z (opposing polarities per phase, matched to radial layer)
    active_ports = [(1, 0.0, 1.0), (2, 180.0, -1.0)] if phase == "A" else [(3, 90.0, 1.0), (4, 270.0, -1.0)]
    passive_ports = [(3, 90.0), (4, 270.0)] if phase == "A" else [(1, 0.0), (2, 180.0)]

    for port_nr, deg, weight in active_ports:
        th = math.radians(deg)
        r_lo, r_hi = (129.0, 135.0) if deg in (0.0, 180.0) else (137.0, 143.0)
        fdtd.AddLumpedPort(
            port_nr,
            50.0,
            [r_lo, th - half_s, 1490.0],
            [r_hi, th + half_s, 1510.0],
            "z",
            excite=weight,
        )
    for port_nr, deg in passive_ports:
        th = math.radians(deg)
        r_lo, r_hi = (129.0, 135.0) if deg in (0.0, 180.0) else (137.0, 143.0)
        fdtd.AddLumpedPort(
            port_nr,
            50.0,
            [r_lo, th - half_s, 1490.0],
            [r_hi, th + half_s, 1510.0],
            "z",
            excite=0.0,
        )

    # Frequency-domain E and H field dumps at ICRH midplane z = 1500 mm
    h_dump = csx.AddDump("H_field_midplane", dump_type=11, frequency=[f0])
    h_dump.AddBox([0.0, 0.0, 1500.0], [215.0, 2.0 * math.pi, 1500.0])

    e_dump = csx.AddDump("E_field_midplane", dump_type=10, frequency=[f0])
    e_dump.AddBox([115.0, 0.0, 1500.0], [145.0, 2.0 * math.pi, 1500.0])

    csx.Write2XML(str(out_dir / f"solomon_t36_icrh_faraday_phase_{phase}.xml"))
    fdtd.Run(str(out_dir), cleanup=True)


if __name__ == "__main__":
    build_and_run_openems(phase="A")
    build_and_run_openems(phase="B")
