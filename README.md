# SOLOMON-T36 Open Propulsion

[![Physics Gates](https://github.com/dithiothreitol/solomon-t36-open-propulsion/actions/workflows/physics-verification.yml/badge.svg)](https://github.com/dithiothreitol/solomon-t36-open-propulsion/actions/workflows/physics-verification.yml)
[![Design Maturity](https://img.shields.io/badge/Maturity-Pre--CDR%20Open%20Reference%20(v1.4)-blue)](docs/en/MODEL_FIDELITY_AND_VALIDATION_EN.md)
[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/dithiothreitol/solomon-t36-open-propulsion/blob/main/sim/python/notebooks/solomon_t36_verification.ipynb)
[![Baseline](https://img.shields.io/badge/Propellant-Liquid%20Argon-orange)](#baseline-specifications)
[![License](https://img.shields.io/badge/License-MIT%20%2F%20CERN--OHL--P%20%2F%20CC--BY--SA-lightgrey)](LICENSE)

Polish front page: [README.pl.md](README.pl.md). TRL-Grounded 200 kWe Flight-Buildable Thruster (`SOLOMON-T200-EM`, v1.4): [English](docs/en/SOLOMON_T200_TRL_DESIGN_EN.md) and [Polish](docs/pl/SOLOMON_T200_TRL_DESIGN_PL.md). Model Fidelity, Maturity Scope, and Literature V&V (v1.3): [English](docs/en/MODEL_FIDELITY_AND_VALIDATION_EN.md) and [Polish](docs/pl/MODEL_FIDELITY_AND_VALIDATION_PL.md). Open Reference Package (v1.0) and 3 kW University Testbed: [English](docs/en/CDR_PACKAGE_V1_EN.md) and [Polish](docs/pl/CDR_PACKAGE_V1_PL.md). Future Fusion Core Study (`SOLOMON-II` v2.0, conditional): [English](docs/en/STUDY_SOLOMON_II_V2_EN.md) and [Polish](docs/pl/STUDY_SOLOMON_II_V2_PL.md). Pre-CDR Multiphysics Report (v0.6 to v1.2): [English](docs/en/PRE_CDR_MULTIPHYSICS_EN.md) and [Polish](docs/pl/PRE_CDR_MULTIPHYSICS_PL.md). Thruster PDR: [English](docs/en/PDR_SOLOMON_T36_EN.md) and [Polish](docs/pl/PDR_SOLOMON_T36_PL.md). Power module PDR (`SOLOMON-P54`): [English](docs/en/PDR_SOLOMON_P54_EN.md) and [Polish](docs/pl/PDR_SOLOMON_P54_PL.md). Parametric CAD workspaces: [Flight Thruster](cad/README.md) and [3 kW Lab Testbed](cad/testbed/README.md).

## Overview

SOLOMON-T36 is an open-source Preliminary Design Review (PDR) of a 3.625 MWe electrodeless RF variable-specific-impulse magnetoplasma thruster. The thruster combines a Helicon plasma source, a two-phase rotating Ion Cyclotron Resonance Heating (ICRH) stage, and a 40 K HTS REBCO superconducting magnetic nozzle operating on liquid argon. Five units (four active and one spare, consuming 14.50 MWe total) form the propulsion cluster for the 15.0 MWe nuclear-electric Mars transfer vehicle SOLOMON-15.

The project explores the closest interplanetary propulsion architecture to the continuous-thrust concept from *The Expanse* that can be grounded in current 2026 materials and physics. A literal 1 g fusion torch drive at $I_{sp} \approx 350\,000\text{ s}$ would require terawatt-scale jet power, square kilometers of radiators, and compact net-gain fusion ($Q_{\text{eng}} > 1$), none of which exist today. This baseline restricts all components to demonstrated physics and industrial material families: HALEU fast fission, closed Brayton conversion, 2G HTS REBCO tape, SiC MOSFET power electronics, sintered AlN ceramics, and pressurized helium cooling.

All design numbers in this repository are checked by automated numerical scripts executed on every push and pull request through GitHub Actions.

## Baseline Specifications

| Parameter | Single Module (`SOLOMON-T36`) | Five-Unit Cluster (`SOLOMON-15`) |
| :--- | :--- | :--- |
| Electrical input | 3.625 MWe from 10 kV DC ship bus | 14.50 MWe propulsion plus 0.50 MWe auxiliary |
| Thruster type | Electrodeless RF (Helicon + 2-phase ICRH + HTS nozzle) | Four active units plus one hot spare (N+1) |
| Propellant | Liquid argon (87 K, 1400 kg/m3) | 278 t liquid argon (199 m3 tank volume) |
| Cruise operating point | $I_{sp} = 4500\text{ s}$, 110.7 N, $\eta_{\text{jet}} = 67.4\%$ | 442.8 N thrust, 10.03 g/s argon flow |
| Variable throttle range | 3000 s (148.4 N) to 5000 s (101.5 N) | 593 N to 406 N at constant input power |
| Axial magnetic field | 3.63 T upstream choke, 1.83 T ICRH beach (ratio 1.98) | 600 A series 2-in-hand REBCO + 200 um Cu ($L_{\text{tot}} = 3.08\text{ H}$) |
| Quench protection | Center-tap $R_{\text{dump}} = 2.5\text{ }\Omega$ ($\pm 750\text{ V}$, $\tau = 1.23\text{ s}$) | Hotspot below 165 K (1.65x margin below 200 K) |
| Liner cooling | 2.5 MPa helium in bonded AlN/Si3N4 micro-channels | $T_{\text{AlN,max}} = 712\text{ K}$, thermal stress 10.9 MPa (SF 29) |
| Hardware mass | 2159 kg including 10% unit margin | 10.80 t cluster; ship $\alpha = 6.34\text{ kg/kWe}$ (20% margin) |
| Reference Mars mission | 6 crew, Earth HEEO to Mars 1-Sol HEMO and return | 364 days total (176 d out, 40 d stay, 148 d back), +11.5 t reserve |

## Open Critical Design Package (CDR v1.0) and 3 kW University Testbed

![SOLOMON-T36 Open CDR Master Envelope and Interface Control Drawing](docs/assets/cdr_sheet1_solomon_t36_envelope.png)

![SOLOMON-T36-LAB 3 kW University Benchtop Assembly and Magnetic Profile](docs/assets/cdr_sheet2_lab_3kw_testbed.png)

The v1.0 Open Critical Design Package under `CERN-OHL-P v2` delivers the flight-baseline Interface Control Document (ICD), criticality-ranked FMEA, 6-gate Qualification Test Plan (including the 500-cycle AlN/Si3N4 Ti-Cu-Ag braze fatigue qualification), and the buildable 1 to 5 kW (3.0 kW nominal) university benchtop demonstrator `SOLOMON-T36-LAB`. The benchtop testbed reproduces the flight magnetic mirror ratio (1.95 vs 1.98) using three water-cooled 10 AWG copper coils (4.11 kW DC, 14.5 kg Cu), a 13.56 MHz SiC Class-DE RF driver, an ISO-K 250 vacuum flange, parametric STEP/STL assemblies in [cad/testbed/](cad/testbed/README.md), and a 13-item university BOM ([docs/testbed/BOM_SOLOMON_LAB_3KW.csv](docs/testbed/BOM_SOLOMON_LAB_3KW.csv), estimated total 21,450 USD). Full documentation is provided in [docs/en/CDR_PACKAGE_V1_EN.md](docs/en/CDR_PACKAGE_V1_EN.md).

## TRL-Grounded 200 kWe Flight-Buildable Thruster (`SOLOMON-T200-EM`, v1.4)

![SOLOMON-T200-EM TRL-Grounded 200 kWe Flight-Buildable Thruster Dashboard](docs/assets/solomon_t200_buildable_design.png)

To bridge the `3 kW` benchtop demonstrator and the long-term `3.625 MWe` baseline using strictly confirmed 2026 experimental hardware (TRL 5 to 9, zero unverified scaling leaps), [docs/en/SOLOMON_T200_TRL_DESIGN_EN.md](docs/en/SOLOMON_T200_TRL_DESIGN_EN.md) and [sim/trl_flight_200kw/solver_t200_buildable.py](sim/trl_flight_200kw/solver_t200_buildable.py) specify the modular **`SOLOMON-T200-EM`** (`200 kWe` nominal / `100 kWe` continuous `VX-200SS` heritage, `300 kg` unit mass):

- **Confirmed hardware envelope:** `45 K` conduction-cooled `12 mm` 2G HTS REBCO coils (`3.06 T` choke / `1.63 T` beach, `2x` active TRL 9 `Air Liquide LPTC-NG` cryocoolers), direct `600 V` DC bus with NASA/ESA heavy-ion SEB-derated `1700 V` SiC MOSFETs (`35.3%` derating), active-metal-brazed `4 mm` AlN (`SF = 25x` even at `-85%` neutron saturation), and TRL 6 `Ti-H2O` heat-pipe radiators (`420 K`, `12.9 m^2`).
- **Full-power qualification in existing chambers:** At `66.7 to 119.7 mg/s` argon, `SOLOMON-T200-EM` fires at full power inside existing NASA Glenn `VF-5` (`P_bg = 3.16e-3 to 5.66e-3 Pa`, `lambda_CEX = 1.62 to 2.92 m`).
- **Closed 2026-TRL missions:** Delivers `20 t` cargo from LEO/GTO to Lunar Gateway NRHO in `169 days` on a `400 kWe` `ROSA` solar tug (`2x T200-EM`, zero reactor), or `45 t` Mars cargo (`HEEO -> Mars HEMO`) in `332 days` on a `1.2 MWe` TRL 6 to 7 `1180 K` Haynes 230 superalloy He-Xe Brayton tug (`5 active + 1 spare`).

## Literature V&V, NEP Neutron Durability, and Reusable EP Toolkit (v1.3)

![SOLOMON-T36 v1.3 Experimental Literature V&V and Neutron Durability Dashboard](docs/assets/solomon_v13_vv_and_radiation.png)

This repository is an **Analytical Open Reference Design and Pre-CDR Baseline** (Phase A / early Phase B maturity; no vacuum-chamber hardware test data have been acquired yet for `SOLOMON-T36` or `SOLOMON-T36-LAB`). Every model assumption, residual, and open unknown is cataloged in [docs/en/MODEL_FIDELITY_AND_VALIDATION_EN.md](docs/en/MODEL_FIDELITY_AND_VALIDATION_EN.md):

- **Blind Experimental Literature V&V ([sim/validation/benchmark_vx200_hdlt.py](sim/validation/benchmark_vx200_hdlt.py)):** Unmodified Stage 1 conservation predicts `74.4%` RF-to-jet efficiency at `4900 s` (`200 kW` argon) versus Ad Astra `VX-200` measured `72 +/- 9%` (`0.27 sigma`, Longmier et al. 2011), `56.1 mN/kW` versus `51 mN/kW` at `1660 s` (`+9.9%` low-Isp neutral/CEX residual), `95.3%` 2D nozzle divergence versus `93 to 96%` measured (Olsen et al. 2015), and `8.5%` (`12.0 mN/kW`) for `SOLOMON-T36-LAB` inside the published 1 to 6 kW argon helicon experimental band (`6 to 20%`, Takahashi 2019/2021).
- **25,000-Hour NEP Neutron Irradiation Audit ([sim/multiphysics/cht_he_aln/solver_aln_neutron_degradation.py](sim/multiphysics/cht_he_aln/solver_aln_neutron_degradation.py)):** Applies Snead (2005) and Yano phonon-scattering degradation for `SOLOMON-P54` fast neutrons. Even under worst-case `-85%` saturation (`k_AlN = 18.0 W/(m*K)`), the helium-cooled 5 mm AlN liner retains `SF = 4.4x` and `T_inner = 777 K`. The governing radiation limit is the **SiC MOSFET PPU** (`1e17 n/m^2`), requiring main shadow-cone placement (`d >= 35 m`, attenuation `<= 1.6e-5`).
- **Reusable Open Electric-Propulsion Modules:** Beyond the full spacecraft study, contributors and university labs can reuse standalone CI-verified modules for Biot-Savart HTS coil forces and 1D/2D REBCO quench, 2D Stix ICRH beach absorption, 2D magnetic-nozzle detachment, 13.56 MHz Class-DE ZVS and L-match design, and noisy Langmuir / B-dot / pendulum thrust-stand data reduction ([sim/testbed/diagnostics/lab_diagnostics_pipeline.py](sim/testbed/diagnostics/lab_diagnostics_pipeline.py)). Independent peer review, 3D solver benchmarks, and hardware measurements are welcome via GitHub Issues and Pull Requests.

## Pre-CDR and Post-CDR Multi-Physics Verification (v0.6 to v1.3)

![SOLOMON-T36 Pre-CDR Multiphysics Verification Dashboard](docs/assets/solomon_t36_multiphysics_precdr.png)

![SOLOMON-T36 v1.2 Advanced Plasma Multiphysics and 3 kW Lab Diagnostics Dashboard](docs/assets/solomon_v12_plasma_and_lab.png)

Coupled multiphysics packages in `sim/multiphysics/`, `sim/validation/`, `sim/trl_flight_200kw/`, and `sim/testbed/` provide runnable native solver decks (openEMS, ElmerFEM/Gmsh, OpenFOAM, and LTspice/ngspice) alongside automated Python PDE/ODE verifiers tested in CI (29 `pytest` gates and 26 `solomon-verify --all` gates covering PDR, Pre-CDR, v1.0 open reference package, v1.1 AlN erosion / P54-B sensitivity / 2D quench, v1.2 2D magnetic-nozzle detachment / 2D Stix ICRH beach / 13.56 MHz Class-DE ZVS and lab diagnostics, v1.3 VX-200 literature V&V and AlN neutron durability, v1.4 `SOLOMON-T200-EM` 200 kWe buildable design, and conditional v2.0 studies). Full details are documented in [docs/en/PRE_CDR_MULTIPHYSICS_EN.md](docs/en/PRE_CDR_MULTIPHYSICS_EN.md) and [docs/testbed/SOP_SOLOMON_LAB_3KW.md](docs/testbed/SOP_SOLOMON_LAB_3KW.md).

## Future Fusion Core Upgrade Study (`SOLOMON-II` v2.0, Conditional)

![SOLOMON-II v2.0 Conditional Fusion Power Core Trade Study](docs/assets/solomon_ii_v2_trade_study.png)

While the locked 2026 flight baseline remains the 15.0 MWe HALEU fast-fission vehicle `SOLOMON-15`, the conditional `SOLOMON-II` study ([docs/en/STUDY_SOLOMON_II_V2_EN.md](docs/en/STUDY_SOLOMON_II_V2_EN.md), verified in `sim/future_v2/solver_solomon_ii_fusion.py`) quantifies the exact terrestrial entry gates ($Q_{\text{eng}} \ge 3.0$, $\eta_{\text{DEC}} \ge 65\%$, $\alpha_{\text{sys}} < 4.5\text{ kg/kWe}$, and W/B4C/LiH shadow shielding) required before a compact pulsed D-3He FRC power core can drop into the locked `IF-01` 10 kV DC bus and drive modular `SOLOMON-T36` liquid-argon clusters (shortening the Mars round trip from 364 days to 342 days at 15 MWe or 288 days at 30 MWe).

## Parametric 3D CAD Quarter-Cutaway

![SOLOMON-T36 Parametric 3D CAD Quarter-Cutaway](docs/assets/solomon_t36_3d_cutaway.png)

Open-hardware STEP AP214 and STL assemblies generated via CadQuery are located in [cad/exports/](cad/README.md), verified interference-free across all 26 concentric components by `cad/verify_cad_geometry.py`.

## Axial Cross-Section and Magnetic Field Profile

![SOLOMON-T36 Axial Cross-Section and Biot-Savart Field Profile](docs/assets/solomon_t36_cross_section.png)

## SOLOMON-15 Vehicle Architecture and 364-Day Mars Mission

![SOLOMON-15 105 m Vehicle Architecture and Verified 364-Day Mars Mission](docs/assets/solomon_15_mars_mission.png)

Both technical figures above are generated programmatically from the verified Biot-Savart and 2-body orbital equations via `docs/assets/generate_diagrams.ps1`.

### 3D JPL Ephemeris Mars Launch Windows (2033 to 2039)

Full 3D eccentric and inclined Earth-Mars-Earth round-trip trajectories are verified in `sim/python/solomon_sim/mars_windows.py` using NASA JPL J2000.0 elements and 8th-order adaptive `DOP853` integration from the locked 440.4 t HEEO departure baseline (278 t liquid argon, 8.0 t 1-Sol HEMO Mars operations):

| Opportunity | Mission Class | Departure UTC | Arrival Mars UTC ($r_{\text{Mars}}$) | Arrival Earth UTC | Out / Stay / Return [d] | Argon Used [t] | Unused Reserve [t] |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| 2033 | Conjunction (DRA 5.0) | 2033-03-25 | 2033-09-16 (1.384 AU) | 2035-11-20 | 175 / 620 / 175 (970 d) | 193.7 | +84.3 |
| 2035 | Conjunction (DRA 5.0) | 2035-06-13 | 2035-12-05 (1.452 AU) | 2038-01-23 | 175 / 605 / 175 (955 d) | 184.7 | +93.3 |
| 2037 | Conjunction (DRA 5.0) | 2037-08-16 | 2038-02-07 (1.588 AU) | 2040-03-08 | 175 / 585 / 175 (935 d) | 250.8 | +27.2 |
| 2039 | Conjunction (DRA 5.0) | 2039-09-30 | 2040-04-22 (1.665 AU) | 2042-05-05 | 205 / 568 / 175 (948 d) | 257.0 | +21.0 |
| 2033 | Opposition (40 d stay) | 2033-03-25 | 2033-09-16 (1.384 AU) | 2034-07-13 | 175 / 40 / 260 (475 d) | 267.2 | +10.8 |
| 2035 | Opposition (40 d stay) | 2035-06-13 | 2035-12-05 (1.452 AU) | 2036-10-25 | 175 / 40 / 285 (500 d) | 271.4 | +6.6 |

## Axial Layout Summary (2800 mm x 920 mm Outer Diameter)

```text
  z [mm]: 150       350         950           1500            2120      2800
           |         |           |              |               |         |
  Ar in  --| W-25Re  |           |              |               |         |
  (2.5g/s) | +Swirl  |           |              |               |         |
           |    +----+------+ +--+---+     +----+-------+    +--+--+      |
           |    | C1: 0.64T | |C2:   |     | C3: 1.83T  |    | C4: |      |
           |    | (HTS 40K) | |3.63T |     | (HTS 40K)  |    |0.64T|      |
           |    | +-------+ | |Choke |     | +--------+ |    +--+--+      |
           |    | |Helicon| | |      |     | |  ICRH  | |       |         |
           |    | |2.0 MHz| | |      |     | |0.704MHz| |       |         |
           | ===|=+=======+=|=+======+=====|=+========+=|=======+         |
           |AlN | ID 300 mm |\ ID 160 mm  /| ID 230 mm  |\ Open nozzle    v
           |5mm | Rp=110 mm | > Rp=46 mm < | Rp=65 mm   | > B -> 5.9 mT
           | ===|===========|==============|============|============+
           |    | Stage 1   |    Choke     | Stage 2    | Stage 3    |
           |    | HELICON   |   (Mirror)   | ICRH       | DETACHMENT |
           |    | (0.44 MW) |              | (2.89 MW)  | (R=1.16 m) |
  B(z):    0.44T    0.64 T       3.63 T       1.83 T       0.64 T     0.07 T
```

## Automated Physics Verification

Six standalone numerical scripts in `sim/` audit the baseline parameters and exit with a non-zero status code if any physical limit or mass closure fails. To run the full suite locally using PowerShell 5.1 on Windows or `pwsh` 7+ on Linux and macOS:

```powershell
pwsh sim/run_all_gates.ps1
```

A matching pure-Python (`numpy` and `scipy`) implementation with interactive Jupyter notebook (`sim/python/notebooks/solomon_t36_verification.ipynb`), CAD interference audit, SOLOMON-P54 reactor/Brayton verifier, and 3D JPL Mars windows optimizer runs via `pytest`:

```bash
pip install ".[dev]"
solomon-verify
pytest -v
```

| Gate | Script | Scope of Verification |
| :---: | :--- | :--- |
| 1 | `sim/stage1_plasma_bfield.ps1` | Finite-solenoid Biot-Savart $B(z)$, monotonic beach, mirror ratio, energy conservation, $3 r_L$ wall clearance |
| 2 | `sim/stage2_magnets_cryo.ps1` | 2D $(B_r, B_z)$ winding fields, $I_{\text{op}}/I_c(40\text{ K}, B_r)$, axial Lorentz forces, quench integral, 40/120 K cryostat |
| 3 | `sim/stage3_rf_ppu.ps1` | Helicon and 2-phase ICRH ohmic and shield losses, matching voltages, N+2 SiC MOSFET ZVS efficiency and $T_j$ |
| 4 | `sim/stage4_thermal_aln.ps1` | NaK RF skin-depth check, AlN thermoelastic stress, 2.5 MPa helium channels, hollow antenna cooling, W-25Re back-plate |
| 5 | `sim/stage5_integration_crossaudit.ps1` | Full mass roll-up, 3-loop ship radiators (1915 m2), 364-day Mars round-trip integration and propellant reserve |
| 6 | `sim/redteam_independent_audit.ps1` | Coupled 4x4 inductance matrix (3.08 H), cryostat bore RF eddy loss, ICRH ion skin depth $d_i/R_p$, 1-Sol HEMO $\Delta v$ |

## Contributing and Work Packages

All five core PDR-to-CDR work packages (`WP-1` through `WP-5`) are now implemented and verified in CI through CDR v1.0. Ongoing university benchtop testing and future v2.0 fusion power core upgrade studies are organized in [CONTRIBUTING.md](CONTRIBUTING.md) and [ROADMAP.md](ROADMAP.md):

- **WP-1 (Plasma and Detachment):** Port the 1D models to Python and NumPy, develop 2D axisymmetric MHD or PIC detachment models, and evaluate RF sheath sputtering on AlN.
- **WP-2 (HTS Magnetics and Quench):** Build 2D/3D FEMM or ElmerFEM coil models, simulate nonlinear transient quench heating, and run buckling FEA on the Ti-6Al-4V compression barrel.
- **WP-3 (RF Antennas and SiC PPU):** Run 3D FDTD simulations (openEMS) of the slotted Mo/AlN Faraday shield and simulate the 10 kV to 800 V LLC plus 704 kHz ZVS inverter in LTspice.
- **WP-4 (3D CAD and Thermal FEA):** Create parametric FreeCAD or CadQuery assemblies in `cad/`, run OpenFOAM conjugate heat transfer for the 2.5 MPa helium channels, and model AlN-to-titanium braze joints.
- **WP-5 (Mars Orbital Mechanics):** Replace the 2D circular integrator with 3D JPL ephemerides for 2033 to 2041 launch windows using optimal low-thrust steering.

### Open-Science Scope

This repository covers open academic and conceptual fundamental research based strictly on publicly available physics and materials literature. Contributors may not submit proprietary data, export-controlled manufacturing drawings (ITAR, EAR, or EU Dual-Use), or restricted nuclear specifications. See [CONTRIBUTING.md](CONTRIBUTING.md) for full guidelines.
