# Contributing to SOLOMON-T36 Open Propulsion

Contributions to SOLOMON-T36 are evaluated based on physical consistency, numerical reproducibility, and clear documentation of assumptions. This guide outlines the verification requirements, active engineering work packages, and scope rules for all contributors.

## 1. Verification Requirement

Every pull request must pass all six automated physics verification gates before merge. Run the suite locally prior to opening a PR:

```powershell
pwsh sim/run_all_gates.ps1
```

When a change alters a subsystem parameter (such as operating current, radiator temperature, ceramic wall thickness, or unit mass), update all downstream stages in `sim/` so that the complete mass, thermal, and Mars trajectory balances remain closed.

If you identify a physical error, an unmodeled loss mechanism, or an optimistic material limit in the baseline, open a `Physics Audit` issue or submit a pull request containing a reproducible test case that demonstrates the failure.

## 2. Active Work Packages

| Work Package | Suggested Open-Source Tools | Initial Tasks |
| :--- | :--- | :--- |
| WP-1: Plasma and Detachment | Python, NumPy, SciPy, WarpX, OpenFOAM | Port `sim/stage1_plasma_bfield.ps1` to Python; implement a 2D axisymmetric magnetic nozzle detachment model; estimate RF sheath sputtering rates on AlN |
| WP-2: HTS Magnetics and Quench | FEMM, ElmerFEM, Python | Build a 2D/3D finite-element coil model for C1 to C4; simulate transient quench temperature $T(t)$ with temperature-dependent $C_p(T)$ and $\rho(T)$; verify Ti-6Al-4V barrel buckling |
| WP-3: RF Antennas and SiC PPU | openEMS, LTspice, KiCad | Run a 3D FDTD simulation of the 24-bar slotted Mo/AlN Faraday shield; simulate the 10 kV to 800 V LLC stage and 704 kHz ZVS inverter in LTspice |
| WP-4: 3D CAD and Thermal FEA | FreeCAD, CadQuery, CalculiX, OpenFOAM | Build a parametric 3D assembly in `cad/`; run conjugate heat transfer (CHT) for the 2.5 MPa helium micro-channels; analyze thermal cycling stress in AlN-to-titanium braze joints |
| WP-5: Mars Orbital Mechanics | Python, Poliastro, PyKEP, SPICE | Upgrade the 2D circular integrator to 3D JPL ephemerides for 2033 to 2041 launch windows with optimal low-thrust steering |

## 3. Open-Science and Export Compliance Policy

This project is limited to open academic and conceptual research derived solely from publicly available scientific literature, textbooks, and commercial datasheets.

Contributors must follow these strict boundaries:
1. Do not commit proprietary designs, confidential employer files, or non-public test data without written public release authorization.
2. Do not commit export-controlled technical data (including ITAR, EAR, or EU Dual-Use controlled propulsion manufacturing drawings, radiation-hardened guidance firmware, or nuclear fuel enrichment and fabrication specifications).
3. Do not submit material related to nuclear weapons or non-peaceful applications.

Keep all pull requests within open fundamental engineering science, generic CAD envelopes, and publicly documented materials.
