# Project Roadmap

## v0.1: Verified Preliminary Design (Completed)
- [x] Finite-solenoid Biot-Savart axial and 2D winding magnetic field solver
- [x] Bottom-up multi-mode plasma energy and momentum balance ($I_{sp}$ from 3000 s to 5000 s)
- [x] 600 A 2-in-hand HTS REBCO quench-safe magnet and 40 K cryostat thermal model
- [x] Helicon and two-phase rotating ICRH antenna, Faraday shield, and N+2 SiC MOSFET PPU model
- [x] Pressurized 2.5 MPa helium AlN micro-channel cooling model (verified in independent audit)
- [x] 364-day autonomous Mars round-trip mission closure using a 1-Sol HEMO parking orbit
- [x] Automated six-gate GitHub Actions physics verification workflow

## v0.3: Python Port, Parametric 3D CAD, and 3D Ephemerides (Completed)
- [x] Pure-Python (`numpy` and `scipy`) implementation of all six verification gates (`sim/python/solomon_sim/`) with Jupyter notebook and `pytest` CI
- [x] Parametric 3D CAD assembly in `cad/` (CadQuery) with full and quarter-cutaway STEP AP214 and STL exports, interference verifier, and analytical 3D cutaway render
- [x] 3D JPL ephemeris Mars transfer optimizer (`mars_windows.py`) verified with `DOP853` across 2033, 2035, 2037, and 2039 launch windows (Conjunction and 40-day Opposition profiles)

## v0.6: Multi-Physics 2D and 3D Simulation (Pre-CDR, Completed)
- [x] 2D Maxwell quasi-static solver and openEMS 3D FDTD deck for the rotating ICRH antenna and 24-bar slotted Faraday shield (`sim/multiphysics/em_icrh_faraday/`)
- [x] Nonlinear NIST cryogenic quench transient PDE solver, NASA SP-8007 Ti-6Al-4V barrel buckling analysis, and ElmerFEM input deck (`sim/multiphysics/quench_buckling/`)
- [x] Coupled 2D/3D finite-volume conjugate heat transfer (CHT) solver and OpenFOAM case deck for the 2.5 MPa helium AlN/Si3N4 cooling shroud (`sim/multiphysics/cht_he_aln/`)
- [x] Time-domain switched ODE circuit solver and LTspice/ngspice netlists for the 10 kV to 800 V LLC and 704 kHz ZVS SiC inverter stages (`sim/multiphysics/spice_ppu/`)
- [x] Companion PDR for the 53.6 MWth HALEU reactor and closed He-Xe Brayton power module (`SOLOMON-P54`, verified in `p54_reactor_brayton.py`)

## v1.0: Open Critical Design Package and University Testbed (Completed)
- [x] Open-hardware Critical Design Review (CDR) drawing package under CERN-OHL-P v2 (`docs/en/CDR_PACKAGE_V1_EN.md`, `docs/pl/CDR_PACKAGE_V1_PL.md`, orthographic ICD and testbed sheets via `cad/generate_cdr_drawings.py`)
- [x] Subscale 1 kW to 5 kW (3.0 kW nominal) university benchtop Helicon and magnetic-nozzle testbed (`SOLOMON-T36-LAB`) with water-cooled copper coils, 13.56 MHz SiC RF driver, parametric STEP/STL CAD (`cad/testbed/`), 13-item BOM, and CI physics verification (`sim/testbed/solver_lab_3kw.py`)

## v2.0: Future Fusion Power Core Upgrade (`SOLOMON-II`, Completed as Conditional Study)
- [x] Conditional integration study replacing the 15 MWe fission core with a compact pulsed D-3He FRC or Direct Fusion Drive power source once terrestrial engineering net gain ($Q_{\text{eng}} > 1$) is demonstrated, retaining the locked `SOLOMON-T36` HTS REBCO magnetic nozzle, `IF-01` 10 kV DC bus, and liquid-argon Mars architecture (`sim/future_v2/solver_solomon_ii_fusion.py`, `docs/en/STUDY_SOLOMON_II_V2_EN.md`, `docs/pl/STUDY_SOLOMON_II_V2_PL.md`)
