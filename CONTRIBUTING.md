# Contributing to SOLOMON-T36 Open Propulsion

Contributions to SOLOMON-T36 are evaluated based on physical consistency, numerical reproducibility, strict adherence to locked baseline boundaries (`AGENTS.md`), and neutral aerospace technical documentation.

## 1. Mandatory Verification Workflow

Every pull request must pass both the cross-platform PowerShell verification suite and the Python test and lint suite before merge. Run all checks locally prior to opening a PR:

```powershell
pwsh sim/run_all_gates.ps1
pip install -e ".[dev,cad]"
solomon-verify --all
pytest -v
ruff check sim/python sim/multiphysics sim/testbed sim/future_v2 cad
```

When a change alters any subsystem parameter (such as coil coordinates, operating current, radiator temperature, ceramic wall thickness, or unit mass), update all downstream stages in `sim/`, `cad/`, and `docs/` so that complete mass, thermal, CAD clearance, and Mars trajectory balances remain closed.

All Markdown files must follow neutral aerospace style (no em-dashes or en-dashes, no exclamation marks outside image syntax, no emojis, no broken relative links, and `CC-BY-SA-4.0` documentation licensing). All `.ps1` scripts in `sim/` and `docs/assets/` must remain pure 7-bit ASCII. These checks run automatically inside `pytest` via `sim/python/solomon_sim/repo_audit.py`.

If you identify a physical error, an unmodeled loss mechanism, or an optimistic material limit in the baseline, open a `Physics Audit` issue or submit a pull request containing a reproducible test case.

## 2. Completed Baselines and Active Post-CDR Work Packages

Work Packages `WP-1` through `WP-5` reached Critical Design Review (`CDR v1.0`) with verified Python multiphysics solvers, parametric 3D CAD STEP/STL assemblies, orthographic ICD drawings, a 3 kW university testbed (`SOLOMON-T36-LAB`), and the conditional `SOLOMON-II` v2.0 fusion study. Active post-CDR research tracks open to contributors include:

| Research Track | Target Tools | Priority Tasks |
| :--- | :--- | :--- |
| Track 1: 2D Plasma Detachment and Stix ICRH Coupling | Python, NumPy, SciPy, WarpX | Model 2D axisymmetric Hall/two-fluid MHD magnetic nozzle detachment and couple the 2D Stix cold/warm plasma dielectric tensor into `solver_em_icrh.py` |
| Track 2: 3 kW University Benchtop Execution (`SOLOMON-T36-LAB`) | KiCad, LTspice, Python, Vacuum Lab | Publish Class-DE 13.56 MHz SiC driver schematics and L-match SPICE netlists for `SOLOMON-T36-LAB`, plus Langmuir/B-dot/thrust-stand data reduction scripts and experimental vacuum test logs |
| Track 3: External Solver Cross-Benchmarking | openEMS, ElmerFEM, OpenFOAM, ngspice | Execute the complete v1.1 native decks (`openems_icrh_faraday.py`, `ti64_barrel.geo`, `elmer_quench_transient.sif`, `openfoam_case/Allrun`) on HPC/Linux nodes and archive benchmark plots |

## 3. Open-Science and Export Compliance Policy

This project is limited to open academic and conceptual research derived solely from publicly available scientific literature, textbooks, and commercial datasheets.

Contributors must follow these strict boundaries:
1. Do not commit proprietary designs, confidential employer files, or non-public test data without written public release authorization.
2. Do not commit export-controlled technical data (including ITAR, EAR, or EU Dual-Use controlled propulsion manufacturing drawings, radiation-hardened guidance firmware, or nuclear fuel enrichment and fabrication specifications).
3. Do not submit material related to nuclear weapons or non-peaceful applications.

Keep all pull requests within open fundamental engineering science, generic CAD envelopes, and publicly documented materials.
