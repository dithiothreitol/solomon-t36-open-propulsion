# SOLOMON-T36-LAB 3 kW Benchtop Testbed CAD Workspace

This directory contains the open-source parametric 3D CAD assembly, geometric clearance verifier, and exported STEP and STL models for the 3.0 kW university benchtop demonstrator (`SOLOMON-T36-LAB`, operating range 1 to 5 kW) under the CERN-OHL-P v2 license.

## Master Envelope Dimensions (CDR v1.0)

| Component | Axial Position $z$ [mm] | Inner Diameter [mm] | Outer Diameter [mm] | Material |
| :--- | :---: | :---: | :---: | :--- |
| Argon swirl feed tube | -40 to 24 | 8 | 16 | 316L Stainless Steel |
| Vacuum port mount flange | 0 to 16 | 16 | 290 (ISO-K 250 / DN250) | 316L Stainless Steel |
| Rear back-plate and injector | 24 to 40 | Solid plate (16 mm thick) | 60 | Water-cooled OFHC Copper |
| Plasma discharge tube | 40 to 460 | 60 | 66 | Fused Quartz (optional sintered AlN) |
| Helicon Nagoya-III antenna | 40 to 160 ($L = 120$) | 70 | 78 | Ag-plated OFHC Copper |
| Structural coil bobbin sleeve | 36 to 440 | 82 | 88 | G10-FR4 Composite |
| Coil L1 (Helicon source) | 40 to 150 ($z_c = 95$) | 96 | 144 | 10 AWG OFHC Copper (110 turns, 16 A) |
| Coil L2 (Magnetic choke) | 185 to 265 ($z_c = 225$) | 90 | 190 | 10 AWG OFHC Copper (325 turns, 80 A) |
| Coil L3 (Magnetic beach) | 305 to 405 ($z_c = 355$) | 104 | 176 | 10 AWG OFHC Copper (195 turns, 60 A) |
| Outer ventilated shroud | 16 to 440 | 212 | 220 | Al-6061-T6 |

## Files and Regeneration Commands

- `cad/testbed/solomon_lab_3kw_cadquery.py`: Parametric CadQuery assembly generator exporting full 360-degree and 270-degree quarter-cutaway B-Rep STEP and STL files.
- `cad/testbed/verify_lab_cad.py`: Pure-Python envelope and solid interference verifier executed automatically in `pytest`.
- `cad/testbed/exports/solomon_lab_3kw_full.step`: Full 360-degree ISO 10303-21 AP214 STEP assembly.
- `cad/testbed/exports/solomon_lab_3kw_cutaway.step`: 270-degree quarter-cutaway ISO 10303-21 AP214 STEP assembly.
- `cad/testbed/exports/solomon_lab_3kw_full.stl` and `cad/testbed/exports/solomon_lab_3kw_cutaway.stl`: Watertight STL meshes.

To verify zero interferences and regenerate the STEP and STL exports:

```powershell
python cad/testbed/verify_lab_cad.py
python -m uv run --python 3.12 --with cadquery cad/testbed/solomon_lab_3kw_cadquery.py
```
