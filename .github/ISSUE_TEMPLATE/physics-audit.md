---
name: Physics Audit or Bug Report
about: Report a physical error, violated assumption, or missing constraint in the baseline design
title: "[AUDIT] "
labels: physics-audit
---

## Subsystem Affected
- [ ] WP-1: Plasma, Detachment, or Axial Magnetic Field
- [ ] WP-2: HTS REBCO Magnets, Quench, or Cryostat
- [ ] WP-3: RF Antennas, Faraday Shield, or SiC PPU
- [ ] WP-4: AlN Thermomechanics, 2.5 MPa He Cooling, or Ar Feed
- [ ] WP-5: Ship Integration or Mars Orbital Mechanics

## Description of Issue
State the equation, physical mechanism, or material limit that is violated or insufficiently modeled.

## Quantitative Evidence
Provide calculations, script output, or peer-reviewed literature references (DOI, NASA TM, or textbook).

## Proposed Resolution
Suggest a design modification or a new automated verification check for `sim/`.
