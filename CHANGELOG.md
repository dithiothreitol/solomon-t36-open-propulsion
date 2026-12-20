# Changelog

All notable engineering releases and verification milestones for `SOLOMON-T36 Open Propulsion` are documented in this file.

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
