# Contributing to SOLOMON-T36 Open Propulsion

Contributions to SOLOMON-T36 are evaluated based on physical consistency, numerical reproducibility, strict adherence to locked baseline boundaries (`AGENTS.md`), and neutral aerospace technical documentation.

## 1. Mandatory Verification Workflow

Every pull request must pass both the cross-platform PowerShell verification suite and the Python test and lint suite before merge. Run all checks locally prior to opening a PR:

```powershell
pwsh sim/run_all_gates.ps1
pip install -e ".[dev,cad]"
solomon-verify --all
pytest -v
ruff check sim/python sim/multiphysics sim/testbed sim/future_v2 sim/validation sim/trl_flight_200kw cad
```

When a change alters any subsystem parameter (such as coil coordinates, operating current, radiator temperature, ceramic wall thickness, or unit mass), update all downstream stages in `sim/`, `cad/`, and `docs/` so that complete mass, thermal, CAD clearance, and trajectory balances remain closed.

All Markdown files must follow neutral aerospace style (no em-dashes or en-dashes, no exclamation marks outside image syntax, no emojis, no broken relative links, and `CC-BY-SA-4.0` documentation licensing). All `.ps1` scripts in `sim/` and `docs/assets/` must remain pure 7-bit ASCII. These checks run automatically inside `pytest` via `sim/python/solomon_sim/repo_audit.py`.

If you identify a physical error, an unmodeled loss mechanism, or an optimistic material limit in the baseline, open a `Physics Audit` issue or submit a pull request containing a reproducible test case.

## 2. Completed Baselines and Active Research Tracks

The repository maintains an Analytical Open Reference Design and Pre-CDR Baseline covering the locked `3.625 MWe` `SOLOMON-T36` baseline, the TRL 5 to 9 buildable `200 kWe` `SOLOMON-T200-EM` modular thruster, the `3.0 kW` university benchtop demonstrator (`SOLOMON-T36-LAB`), and the conditional `SOLOMON-II` v2.0 fusion study. Active open tracks inviting external contributors (tracked in GitHub Issues `#1` through `#6`) include:

| Research Track | Target Tools | Priority Open Tasks |
| :--- | :--- | :--- |
| Track 1: 3 kW Benchtop Hardware & VNA Testing | NanoVNA, KiCad 8, Vacuum Chamber | Build 10 W scale Nagoya-III antenna + L-match mockup and upload Touchstone `.s1p` data (Issue `#1`); design KiCad 13.56 MHz SiC Class-DE gate-driver PCB (Issue `#2`) |
| Track 2: 3D External Solver Cross-Benchmarking | OpenFOAM, openEMS, ElmerFEM/Gmsh | Run `openfoam_case/Allrun` (Issue `#3`), `openems_icrh_faraday.py` (Issue `#4`), and `ti64_barrel.geo` / `rebco_turn.geo` ElmerFEM decks (Issue `#5`) and publish 3D vs 2D benchmarks |
| Track 3: High-Fidelity Orbital & Plasma Kinetics | GMAT, Copernicus, WarpX / PIC | Verify planetocentric HEEO/HEMO low-thrust spirals in GMAT/Copernicus (Issue `#6`), add 100 us RF mode-jump transient dynamics, and cross-check 3D kinetic plasma detachment |

## 3. Open-Science and Export Compliance Policy

This project is limited to open academic and conceptual research derived solely from publicly available scientific literature, textbooks, and commercial datasheets.

Contributors must follow these strict boundaries:
1. Do not commit proprietary designs, confidential employer files, or non-public test data without written public release authorization.
2. Do not commit export-controlled technical data (including ITAR, EAR, or EU Dual-Use controlled propulsion manufacturing drawings, radiation-hardened guidance firmware, or nuclear fuel enrichment and fabrication specifications).
3. Do not submit material related to nuclear weapons or non-peaceful applications.

Keep all pull requests within open fundamental engineering science, generic CAD envelopes, and publicly documented materials.
