---
name: Engineering Proposal
about: Propose a simulation, CAD assembly, FEA study, or subsystem refinement
title: "[WP-X] "
labels: enhancement
---

## Work Package
Specify WP-1 through WP-5 (see `CONTRIBUTING.md`).

## Objective
Describe which design uncertainty this contribution addresses on the path from PDR (v0.1) to CDR (v1.0).

## Tools and Reproducibility
List the open-source tools used (Python, FreeCAD, CadQuery, openEMS, FEMM, OpenFOAM, LTspice) and confirm that no proprietary or export-controlled material is included.

## Verification Checklist
- [ ] Confirmed mass, power, and thermal consistency against `sim/run_all_gates.ps1` (6/6 gates passing)
