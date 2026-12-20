# Parametric 3D CAD Workspace

This directory stores the open-source parametric 3D CAD assembly, geometric interference verifier, analytical cutaway renderer, and exported STEP/STL models for the SOLOMON-T36 thruster under the CERN-OHL-P v2 license.

![SOLOMON-T36 Parametric 3D CAD Quarter-Cutaway](../docs/assets/solomon_t36_3d_cutaway.png)

## Master Envelope Dimensions (Baseline PDR v0.3)

| Component | Axial Position $z$ [mm] | Inner Diameter [mm] | Outer Diameter [mm] | Material |
| :--- | :---: | :---: | :---: | :--- |
| Upstream back-plate | 146 to 150 | Solid plate (4 mm thick) | 300 | W-25Re (rear NaK-78 cooled) |
| AlN liner (Helicon section) | 150 to 750 | 300 | 310 (+ 12 mm Si3N4 He shroud) | Sintered AlN (5 mm wall) |
| AlN liner (Choke section) | 750 to 1150 | 160 | 170 (+ 12 mm Si3N4 He shroud) | Sintered AlN (5 mm wall) |
| AlN liner (ICRH section) | 1150 to 1900 | 230 | 240 (+ 12 mm Si3N4 He shroud) | Sintered AlN (5 mm wall) |
| Helicon antenna | 280 to 420 ($L = 140$) | 324 | 348 (Ag-Cu-Cr-Zr hollow straps) | Ag-plated Cu-Cr-Zr |
| Slotted Faraday shield | 1200 to 1800 | 252 | 256 (24 axial bars) | Mo/W on AlN insulators |
| ICRH 2-phase antenna | 1220 to 1780 ($L = 560$) | 258 | 286 (4 axial straps + rings) | Ag-plated Cu-Cr-Zr |
| Coil C1 (Helicon) | 70 to 630 ($z_c = 350$) | 440 | 480 | 600 A 2-in-hand REBCO + Cu |
| Coil C2 (Choke) | 790 to 1110 ($z_c = 950$) | 360 | 470 | 600 A 2-in-hand REBCO + Cu |
| Ti compression barrel | 1110 to 1240 | 456 | 468 (6 mm wall, 40 K) | Ti-6Al-4V |
| Coil C3 (ICRH) | 1240 to 1800 ($z_c = 1520$) | 460 | 520 | 600 A 2-in-hand REBCO + Cu |
| Coil C4 (Nozzle) | 2000 to 2240 ($z_c = 2120$) | 680 | 730 | 600 A 2-in-hand REBCO + Cu |
| Stepped warm bore (380 K) | 40 to 2320 | 390 / 290 / 430 / 610 | 400 / 300 / 440 / 620 | Ti-6Al-4V (+ 0.5 mm Ag/Cu in ICRH) |
| 120 K thermal shield | 60 to 2300 | 790 | 796 | Al-6061 + MLI |
| Cryostat outer vessel | 40 to 2320 | 904 | 920 | Ti-6Al-4V / CFRP |

Note on CAD clearance refinement: the 380 K cryostat inner warm bore is stepped axially (ID 390 mm in Helicon, 290 mm in Choke, 430 mm in ICRH with the 0.5 mm Ag-plated Cu RF eddy liner, and 610 mm in the open magnetic nozzle) so that all four coils clear the warm bore with at least 15 mm of radial vacuum and MLI insulation space. The Ti-6Al-4V compression barrel sits at $R_{\text{mean}} = 231\text{ mm}$ between coils C2 and C3 (18.9 MPa axial stress, safety factor 58).

## Files and Regeneration Commands

- `cad/solomon_t36_cadquery.py`: Parametric CadQuery assembly generator exporting full 360-degree and 270-degree quarter-cutaway B-Rep STEP and STL files.
- `cad/verify_cad_geometry.py`: Pure-Python envelope and solid interference verifier executed automatically in `pytest`.
- `cad/render_3d_cutaway.py`: Analytical 3D CSG studio raytracer rendering the quarter-cutaway CAD model with the Biot-Savart ionized argon plasma flux tube.
- `cad/exports/solomon_t36_assembly.step`: Full 360-degree ISO 10303-21 AP214 STEP assembly.
- `cad/exports/solomon_t36_cutaway.step`: 270-degree quarter-cutaway ISO 10303-21 AP214 STEP assembly.
- `cad/exports/solomon_t36_full.stl` and `cad/exports/solomon_t36_cutaway.stl`: Watertight 3D printable and viewable STL meshes.

To regenerate STEP and STL exports using CadQuery:

```powershell
python -m uv run --python 3.12 --with cadquery cad/solomon_t36_cadquery.py
```

To verify zero interferences and regenerate the 3D cutaway render:

```powershell
python cad/verify_cad_geometry.py
python cad/render_3d_cutaway.py
```
