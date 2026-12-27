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

## v1.0 to v1.0.1: Open Reference Package, 3 kW University Testbed, and Audit Hygiene (Completed)
- [x] Open-hardware Pre-CDR reference package under CERN-OHL-P v2 (`docs/en/CDR_PACKAGE_V1_EN.md`, `docs/pl/CDR_PACKAGE_V1_PL.md`, orthographic ICD and testbed sheets via `cad/generate_cdr_drawings.py`)
- [x] Subscale 1 kW to 5 kW (3.0 kW nominal) university benchtop Helicon and magnetic-nozzle testbed (`SOLOMON-T36-LAB`) with water-cooled copper coils, 13.56 MHz SiC RF driver, parametric STEP/STL CAD (`cad/testbed/`), 13-item BOM, and CI physics verification (`sim/testbed/solver_lab_3kw.py`)
- [x] Automated repository integrity gate (`repo_audit.py`), unified `CC-BY-SA-4.0` doc licensing, `CITATION.cff`, `CHANGELOG.md`, and `solomon-verify --all`

## v1.1 to v1.2: Deep Multiphysics, Plasma Solvers, and 3 kW Lab Electronics/Diagnostics (Completed)
- [x] 25,000-hour AlN RF sheath sputtering erosion solver (`solver_aln_erosion.py`), conservative 1450 K Mo-TZM Brayton (`P54-B`) Mars mission sensitivity, 2D turn-to-turn quench, and complete native external decks (openEMS, ElmerFEM/Gmsh, OpenFOAM)
- [x] 2D axisymmetric Alfven-Mach magnetic-nozzle detachment solver (`solver_mhd_detachment.py`) and 2D coupled Stix dielectric tensor ICRH magnetic beach solver (`solver_icrh_stix.py`)
- [x] Runnable 13.56 MHz SiC Class-DE SPICE netlist (`lab_13p56mhz_class_de.cir`), L-match verifier, noisy Langmuir / B-dot / pendulum thrust-stand reduction pipeline (`lab_diagnostics_pipeline.py`), and university SOP (`SOP_SOLOMON_LAB_3KW.md`)

## v1.3 to v1.4: Experimental Literature V&V, NEP Neutron Audit, and TRL-Grounded 200 kWe Thruster (Completed)
- [x] Blind experimental literature V&V benchmark against Ad Astra `VX-200` and Takahashi 1 to 6 kW argon helicon data (`sim/validation/benchmark_vx200_hdlt.py`)
- [x] 25,000-hour NEP fast-neutron degradation audit for AlN, REBCO, and SiC PPU (`solver_aln_neutron_degradation.py`) and bilingual Model Fidelity Matrix (`MODEL_FIDELITY_AND_VALIDATION_EN.md`)
- [x] TRL 5 to 9 flight-buildable modular thruster (`SOLOMON-T200-EM`, 200 kWe, NASA VF-5 qualified, 600 V SEB-safe SiC, 45 K REBCO + LPTC-NG, closed SEP cislunar and Haynes-230 1180 K Mars cargo missions)

## v1.5: Audit Hardening & Detailed 3D Mechanical CAD / Structural Design for `SOLOMON-T200-EM` (Completed)
- [x] External solver deck fixes (openEMS isolated ICRH phases and cylindrical BCs, OpenFOAM complete kOmegaSST fields and solid patches, Elmer linear buckling stability mode and `rebco_turn.geo`, 1:1.58 balun in 13.56 MHz SPICE)
- [x] Full structural engineering solver for `SOLOMON-T200-EM` (8.4 g / 4.0 g launch loads, NASA SP-8007 buckling, G10 cryo struts modal > 55 Hz, VDI 2230 bolted flanges, exact B-Rep CoM/MOI, manufacturing BOM)
- [x] Detailed multi-part CadQuery 3D B-Rep CAD (`cad/t200/`), STEP/STL exports, interactive browser 3D viewer, and multi-sheet ISO structural engineering drawings

## v2.0: Future Fusion Power Core Upgrade (`SOLOMON-II`, Completed as Conditional Study)
- [x] Conditional integration study replacing the 15 MWe fission core with a compact pulsed D-3He FRC or Direct Fusion Drive power source once terrestrial engineering net gain ($Q_{\text{eng}} > 1$) is demonstrated (`sim/future_v2/solver_solomon_ii_fusion.py`, `docs/en/STUDY_SOLOMON_II_V2_EN.md`, `docs/pl/STUDY_SOLOMON_II_V2_PL.md`)
