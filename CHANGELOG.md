# Changelog

All notable engineering releases and verification milestones for `SOLOMON-T36 Open Propulsion` are documented in this file.

## [1.5.0] - 2026-12-27

### Added
- **Full Structural and Mechanical Engineering Solver for `SOLOMON-T200-EM` (`sim/trl_flight_200kw/solver_t200_structural.py`):** Verifies complete mechanical closure under NASA GEVS launch loads (`8.4 g` axial, `4.0 g` lateral), 1-bar ground vacuum testing, `300 K -> 45 K` differential thermal contraction, `69.2 kN` inter-coil Lorentz compression, and `0.8 MPa` cooling pressure (`1.2 MPa` proof): bottom-up `300.0 kg` mass (`128.0 kg` 45 K cold mass), `z_CoM = 634.1 mm` within `0.9 mm` of the 4-point Ti-6Al-4V gimbal plane (`z = 635.0 mm`, `SF_yield = 31.5x`), `OD 590 mm x 5 mm` Ti-6Al-4V cryostat (`NASA SP-8007 SF = 212.9x`, 1-bar collapse `SF = 9.2x`), 6-strut tangential V-truss `G10-FR4` cryo suspension (`OD 28/23 mm`, `42 deg`, `Euler SF = 6.4x`, `f_lat = 73.0 Hz > 55 Hz`, `Q_45K = 0.26 W`), `8 mm` Ti-6Al-4V Lorentz barrel (`SP-8007 SF = 338x`), `12x M10 A286` cryo tie-rods (`SF = 2.76x`), `24x M10` Helicoflex vacuum flanges (`SF = 2.00x`, seal clamp `1.43x`), and `0.8 MPa` Si3N4 jacket (`SF_proof = 17.6x`).
- **Detailed Multi-Part 3D B-Rep CAD, WebGL Viewer, BOM, and 2-Sheet ISO Blueprints (`cad/t200/`):** Added 39-zone zero-interference envelope verifier (`cad/t200/verify_t200_cad.py`), multi-part CadQuery B-Rep generator (`cad/t200/solomon_t200_cadquery.py`), full and quarter-cutaway `STEP AP214` / `STL` exports (`cad/t200/exports/`), offline interactive WebGL 3D cutaway viewer (`cad/t200/viewer_t200_3d.html`), direct B-Rep 3D cutaway render (`docs/assets/solomon_t200_em_3d_cutaway.png`), 2-sheet orthographic ISO structural drawings (`docs/assets/t200_sheet1_assembly_cross_section.png`, `docs/assets/t200_sheet2_structural_details.png`), 22-item manufacturing BOM (`docs/t200/BOM_SOLOMON_T200_EM.csv`, `300.0 kg`), and bilingual structural design reports (`docs/en/SOLOMON_T200_STRUCTURAL_DESIGN_EN.md`, `docs/pl/SOLOMON_T200_STRUCTURAL_DESIGN_PL.md`).
- **Expanded CI Coverage:** Extended `solomon-verify --all` to 28 gates, `pytest` CI to 32 automated gates (including external solver deck syntax checks and notebook JSON integrity), and updated `sim/python/notebooks/solomon_t36_verification.ipynb` to v1.5.

### Fixed
- **External Multiphysics Solver Decks (Audit Hardening):**
  - `openems_icrh_faraday.py` and `cad/solomon_t36_cadquery.py`: Electrically isolated ICRH Phase A and Phase B radial/axial end rings (`2 mm` gap) to prevent quadrature shorting, and corrected cylindrical openEMS boundary conditions to `["PMC", "PML_8", "PBC", "PBC", "PML_8", "PML_8"]`.
  - `openfoam_case/`: Added missing `0/helium_channel/{k,omega,nut,alphat,p}` turbulence/pressure fields, `front_back_insulated` axial patches in `blockMeshDict` and solid `0/*/T` files, and dedicated `system/fvSchemes.solid` / `system/fvSolution.solid` configs in `Allrun`.
  - `elmer_quench_buckling.sif` & `rebco_turn.geo`: Added `Stability Analysis = Logical True` so Elmer executes linear eigenvalue buckling rather than modal vibration, and supplied the missing `rebco_turn.geo` mesh script for `elmer_quench_transient.sif`.
  - `lab_13p56mhz_class_de.cir` & `llc_10kv_800v_50khz.cir`: Corrected Class-DE balun turns ratio to `NBAL = 1.5811` (`50 Ohm -> 20.0 Ohm`, delivering `3.06 kW` at `400 V`), updated duty/capacitor comments (`36%`, `444 pF`), removed floating node `VBUS bus_p` from the LLC netlist, and added the `470 pF 15 kV` fixed ceramic shunt pad to `BOM_SOLOMON_LAB_3KW.csv`.
  - Clarified Kapton-insulated (`1e21 n/m^2`) vs bare REBCO (`3e22 n/m^2`) neutron limits in `solver_aln_neutron_degradation.py`, documented NASA/ESA SEB `6 to 8x` series `3.3 kV` SiC implications on the `10 kV` baseline in `MODEL_FIDELITY_AND_VALIDATION`, and split the `1180 K` Haynes-230 NEP Brayton radiator into a two-zone `680 -> 520 K` Inconel-K + `520 -> 465 K` Ti-H2O design in `SOLOMON_T200_TRL_DESIGN`.

## [1.4.0] - 2026-12-27

### Added
- **Confirmed 2026 Experimental State-of-the-Art Synthesis & TRL-Grounded Flight-Buildable Thruster (`SOLOMON-T200-EM`, `sim/trl_flight_200kw/solver_t200_buildable.py`):** Compiles confirmed 2011 to 2026 experimental hardware benchmarks (`VX-200` / `VX-200SS` 88-hour TRL 5 endurance, `X3` / `SX3`, Zenno/Robinson space 2G HTS REBCO, TRL 9 `Air Liquide LPTC-NG` 45 to 50 K pulse-tube cryocoolers, NASA NEPP / ESA `<= 50%` heavy-ion SEB SiC MOSFET derating, `Ag-Cu-Ti` vacuum-brazed AlN/Si3N4, TRL 6 NASA GRC / ACT `Ti-H2O` heat-pipe radiators, Creare `90 K` ZBO liquid argon storage, `1180 K` Haynes 230 superalloy He-Xe Brayton, and NASA Glenn `VF-5` chamber pumping) into a buildable `200 kWe` modular thruster (`300.0 kg`, `3.06 T` choke / `1.63 T` beach, `35.3%` SiC SEB derating, `SF = 25x` AlN under `-85%` neutron saturation).
- **Full-Power Qualification & Closed 2026-TRL Missions:** Verifies full-power firing inside existing NASA `VF-5` (`P_bg = 3.16e-3 to 5.66e-3 Pa`), plus two closed flight missions with zero unproven power cores: Option A `400 kWe` `ROSA` SEP cislunar tug (`20 t` payload to Lunar NRHO in `169 days`, `+3.0 t` Ar reserve) and Option B `1.2 MWe` Haynes 230 `1180 K` superalloy NEP Mars cargo tug (`45 t` payload Earth HEEO to Mars 1-Sol HEMO in `332 days`, `+11.4 t` Ar reserve).
- **Bilingual Documentation, Dashboard & Expanded CI:** Added `docs/en/SOLOMON_T200_TRL_DESIGN_EN.md`, `docs/pl/SOLOMON_T200_TRL_DESIGN_PL.md`, 4-panel dashboard `docs/assets/solomon_t200_buildable_design.png`, updated Colab notebook, expanded `solomon-verify --all` to 26 gates, and expanded `pytest` CI to 29 automated gates.

## [1.3.0] - 2026-12-20

### Added
- **Blind Experimental Literature V&V Benchmark (`sim/validation/benchmark_vx200_hdlt.py`):** Evaluates unmodified Stage 1, 2D multiphysics, and 3 kW testbed solvers against peer-reviewed vacuum-chamber data from Ad Astra `VX-200` (Longmier et al. 2011; Olsen et al. 2015) and 1 to 6 kW argon helicon thrusters (Takahashi 2019, 2021), achieving `74.4%` vs `72 +/- 9%` at `4900 s` (`0.27 sigma`), `95.3%` vs `93 to 96%` nozzle divergence, and transparent reporting of low-Isp neutral/CEX (`+9.9%`) and idealized 2D Stix (`+9.1%`) residuals.
- **25,000-Hour NEP Neutron Irradiation Audit (`sim/multiphysics/cht_he_aln/solver_aln_neutron_degradation.py`):** Models Snead (2005) and Yano phonon-scattering degradation of sintered AlN under `SOLOMON-P54` fast neutrons (`E > 0.1 MeV`), proving AlN liner survival (`SF = 4.4x`, `T_inner = 777 K`) even at worst-case `-85%` saturation (`18.0 W/(m*K)`) while establishing that SiC MOSFET PPU displacement damage (`1e17 n/m^2`) governs main shadow-cone placement (`d >= 35 m`, attenuation `<= 1.6e-5`).
- **Model Fidelity, Maturity Scope, and Validation Matrix (`docs/en/MODEL_FIDELITY_AND_VALIDATION_EN.md`, `docs/pl/MODEL_FIDELITY_AND_VALIDATION_PL.md`):** Explicitly clarifies Pre-CDR Open Reference Design maturity (Phase A / early Phase B, zero hardware test data yet), catalogs every model boundary and open unknown, and pairs with the 4-panel dashboard `docs/assets/solomon_v13_vv_and_radiation.png`.
- **Community Onboarding & Expanded CI:** Added one-click Google Colab notebook badge to `README.md` and `README.pl.md`, highlighted reusable standalone EP modules, expanded `solomon-verify --all` to 25 gates, and expanded `pytest` CI to 28 automated gates.

## [1.2.0] - 2026-12-20

### Added
- **2D Axisymmetric Magnetic Nozzle Detachment (`sim/multiphysics/plasma_nozzle/solver_mhd_detachment.py`):** Solves exact Biot-Savart 2D $(B_r, B_z)$ and two-fluid Alfven-Mach ion demagnetization streamlines from $z = 1.50\text{ m}$ to $5.00\text{ m}$, verifying detachment at $z_{\text{det}} = 4.12\text{ m}$ ($B_{\text{det}} = 5.77\text{ mT}$), exit $M_A = 3.27$, 16.9 deg plume half-angle, +5.3 deg inward detachment relative to flaring vacuum field lines, 95.3% 2D geometric divergence efficiency, and 0.0% ion turn-back.
- **2D Coupled Stix Tensor ICRH Magnetic Beach (`sim/multiphysics/em_icrh_faraday/solver_icrh_stix.py`):** Solves the 2-component coupled cylindrical Maxwell system for $(E_r, E_\theta)$ with warm-damped argon Stix dielectric elements across 33 axial beach slices ($z = 1.22\text{ to }1.78\text{ m}$), deriving first-principles plasma loading resistance $R_{p,\text{Stix}} = 3.41\text{ }\Omega$ (18.7x mode selectivity, 78.8% deep core deposition, 94.9% coupled ICRH efficiency, 2.26% Poynting conservation error).
- **3 kW University Testbed Electronics & Diagnostics Suite:** Added runnable 13.56 MHz SiC Class-DE SPICE netlist (`sim/testbed/lab_13p56mhz_class_de.cir`), event-aligned ZVS and 1 to 5 kW L-match verifier (`sim/testbed/lab_electronics_spice.py`: `0.0 V` ZVS turn-on, 96.4% efficiency, `VSWR = 1.000` with 470 pF shunt pad + BOM 15 to 500 pF vacuum variable capacitors), complete Langmuir/B-dot/pendulum data-reduction pipeline (`sim/testbed/diagnostics/lab_diagnostics_pipeline.py`), and laboratory Standard Operating Procedure (`docs/testbed/SOP_SOLOMON_LAB_3KW.md`).
- **v1.2 Technical Dashboard & Expanded CI:** Added 4-panel verification dashboard (`docs/assets/solomon_v12_plasma_and_lab.png`), expanded `solomon-verify --all` to 23 gates, and expanded `pytest` CI to 26 automated gates.

## [1.1.0] - 2026-12-20

### Added
- **25,000-Hour AlN RF Sheath Erosion Solver (`sim/multiphysics/em_icrh_faraday/solver_aln_erosion.py`):** Couples WP-3 2D capacitive sheath fields into the Yamamura-Tawara / Bohdansky sputtering model for Ar+ on sintered AlN, confirming 3.65 mm failure without the Faraday shield versus 0.047 mm recession (99.06% wall retained) with the locked 24-bar Mo/W shield.
- **Conservative 1450 K Turbine Sensitivity (`sim/python/solomon_sim/p54_mission_sensitivity.py`):** Couples the higher-TRL uncooled 1450 K Mo-TZM Brayton fallback (`P54-B`) end-to-end with `DOP853` Mars trajectory closure, proving mission closure in 384 days (481.3 t HEEO, +12.7 t argon reserve) without relying on 1800 K turbine creep life.
- **Wide-Zone 1D and 2D Turn-to-Turn Quench (`solver_quench_buckling.py`):** Extended WP-2 quench verification with a 0.70 m wide-turn 1D case (100.7 K peak) and a 5-turn 2D axial-radial Kapton-insulated pancake quench model (80.0 K peak).
- **Complete Runnable External Solver Decks:** Added 4 quadrature `AddLumpedPort` feeds in `openems_icrh_faraday.py`, added Gmsh 3D mesh script `ti64_barrel.geo` and transient quench deck `elmer_quench_transient.sif` for ElmerFEM, and added full `blockMeshDict`, `fvSchemes`, `fvSolution`, `thermophysicalProperties`, `0/` boundary fields, and `Allrun` script to `openfoam_case/`.
- **Expanded Verification Coverage:** Updated `sim/python/notebooks/solomon_t36_verification.ipynb` to cover the full v0.1 through v2.0 stack, expanded `solomon-verify --all` to 19 gates, and expanded `pytest` CI to 22 automated gates.

## [1.0.1] - 2026-12-20

### Fixed and Synchronized
- Unified documentation license headers in `docs/en/CDR_PACKAGE_V1_EN.md` and `docs/pl/CDR_PACKAGE_V1_PL.md` to `CC-BY-SA-4.0` to match `LICENSE` and `README.md`.
- Unified SiC MOSFET voltage class specifications across `CDR_PACKAGE_V1` and `sim/multiphysics/spice_ppu/` (four series-stacked 3.3 kV SiC switches on the 10 kV LLC primary and 1700 V SiC MOSFET full-bridge on the 800 V DC RF inverter).
- Synchronized coil C4 axial center magnetic induction to `0.64 T` (`z = 2.12 m`) in `README.md` and `docs/assets/generate_diagrams.ps1`, and aligned Stage 6 Audit 4 (`sim/redteam_independent_audit.ps1`, `stage6_redteam.py`) to the locked `2.5 MPa` helium liner cooling baseline.
- Stripped UTF-8 BOM from `docs/pl/PDR_SOLOMON_T36_PL.md`, removed tracked `uv.lock`, and bumped `pyproject.toml` to `1.0.1`.

### Added
- Automated repository integrity checker (`sim/python/solomon_sim/repo_audit.py`) integrated into `pytest` CI to enforce zero broken relative Markdown links, strict aerospace style compliance, pure 7-bit ASCII PowerShell scripts, and uniform `CC-BY-SA-4.0` documentation headers.
- Extended `solomon-verify` CLI with `--all` flag running all baseline, Pre-CDR multiphysics, CAD, 3 kW lab testbed, and conditional v2.0 verification gates.
- Added `CITATION.cff`, `CHANGELOG.md`, and modernized `CONTRIBUTING.md` for post-CDR contributors.

## [1.0.0] - 2026-12-20

### Added
- Open Critical Design Review (CDR v1.0) bilingual package (`docs/en/CDR_PACKAGE_V1_EN.md`, `docs/pl/CDR_PACKAGE_V1_PL.md`) covering Ship-to-Thruster ICD (`IF-01` through `IF-07`), 8-mode criticality-ranked FMEA, and 6-gate Qualification Test Plan (`QT-01` through `QT-06`).
- ISO-style open orthographic CDR blueprint sheets (`cad/generate_cdr_drawings.py`, `cdr_sheet1_solomon_t36_envelope.png`, `cdr_sheet2_lab_3kw_testbed.png`) under `CERN-OHL-P v2`.
- Complete 1 to 5 kW (3.0 kW nominal) university benchtop demonstrator (`SOLOMON-T36-LAB`) with executable Biot-Savart/plasma/vacuum solver (`sim/testbed/solver_lab_3kw.py`), zero-interference CadQuery STEP/STL assembly (`cad/testbed/`), and 13-item BOM (`docs/testbed/BOM_SOLOMON_LAB_3KW.csv`).
- Companion conditional future fusion upgrade study `SOLOMON-II` (`sim/future_v2/solver_solomon_ii_fusion.py`, `docs/en/STUDY_SOLOMON_II_V2_EN.md`, `docs/pl/STUDY_SOLOMON_II_V2_PL.md`) quantifying terrestrial `Q_eng > 1` entry gates and 40 K REBCO neutron shielding trades while preserving the locked 2026 HALEU fission baseline.

## [0.6.0] - 2026-12-20

### Added
- Four coupled Pre-CDR multi-physics verification packages in `sim/multiphysics/`: 2D EM Faraday shield (`solver_em_icrh.py` + openEMS deck), NIST cryogenic quench PDE and NASA SP-8007 Ti-6Al-4V barrel buckling (`solver_quench_buckling.py` + ElmerFEM deck), 2D/3D FVM 2.5 MPa helium AlN/Si3N4 CHT (`solver_cht_he_aln.py` + OpenFOAM case), and time-domain switched 10 kV LLC + 703.8 kHz ZVS SiC PPU (`solver_spice_ppu.py` + SPICE netlists).
- Bilingual Pre-CDR report (`docs/en/PRE_CDR_MULTIPHYSICS_EN.md`, `docs/pl/PRE_CDR_MULTIPHYSICS_PL.md`) and 4-panel verification dashboard.

## [0.3.0] - 2026-12-20

### Added
- Pure-Python (`numpy`, `scipy`) verification suite (`sim/python/solomon_sim/`) with `pytest` CI, `ruff` linting, and interactive Jupyter notebook.
- Parametric 3D CAD assembly (`cad/solomon_t36_cadquery.py`), interference checker (`cad/verify_cad_geometry.py`), analytical 3D cutaway renderer (`cad/render_3d_cutaway.py`), and STEP AP214 / STL exports.
- 3D JPL ephemeris Mars launch window optimizer across 2033 to 2039 (`mars_windows.py`) and companion 53.6 MWth HALEU reactor / He-Xe Brayton PDR (`SOLOMON-P54`).

## [0.1.0] - 2026-12-20

### Added
- Locked Preliminary Design Review (PDR) baseline for `SOLOMON-T36` (3.625 MWe) and `SOLOMON-15` (15.0 MWe, 364-day liquid-argon Mars mission) with six automated PowerShell physics verification gates and GitHub Actions CI.
