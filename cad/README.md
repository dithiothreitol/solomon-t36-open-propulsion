# Parametric 3D CAD Workspace

This directory stores open-source 3D CAD assemblies for the SOLOMON-T36 thruster under the CERN-OHL-P v2 license.

## Master Envelope Dimensions (Baseline PDR v0.1)

| Component | Axial Position $z$ [mm] | Inner Diameter [mm] | Outer Diameter [mm] | Material |
| :--- | :---: | :---: | :---: | :--- |
| Upstream back-plate | 150 | Solid plate (4 mm thick) | 300 | W-25Re (rear NaK-78 cooled) |
| AlN liner (Helicon section) | 150 to 750 | 300 | 310 (+ 12 mm Si3N4 He shroud) | Sintered AlN (5 mm wall) |
| AlN liner (Choke section) | 750 to 1150 | 160 | 170 (+ 12 mm He shroud) | Sintered AlN (5 mm wall) |
| AlN liner (ICRH section) | 1150 to 1900 | 230 | 240 (+ 12 mm He shroud) | Sintered AlN (5 mm wall) |
| Helicon antenna | 280 to 420 ($L = 140$) | 324 | 348 (24 mm OD tube) | Ag-plated Cu-Cr-Zr |
| ICRH 2-phase antenna | 1220 to 1780 ($L = 560$) | 258 | 286 (28 mm OD tube) | Ag-plated Cu-Cr-Zr |
| Slotted Faraday shield | 1200 to 1800 | 252 | 256 (24 axial bars) | Mo/W on AlN insulators |
| Coil C1 (Helicon) | 70 to 630 ($z_c = 350$) | 440 | 480 | 600 A 2-in-hand REBCO + Cu |
| Coil C2 (Choke) | 790 to 1110 ($z_c = 950$) | 360 | 470 | 600 A 2-in-hand REBCO + Cu |
| Coil C3 (ICRH) | 1240 to 1800 ($z_c = 1520$) | 460 | 520 | 600 A 2-in-hand REBCO + Cu |
| Coil C4 (Nozzle) | 2000 to 2240 ($z_c = 2120$) | 680 | 730 | 600 A 2-in-hand REBCO + Cu |
| Cryostat vessel | 40 to 2320 | 430 (0.5 mm Ag/Cu bore liner) | 920 | Ti-6Al-4V / CFRP with MLI |

## Open CAD Tasks (WP-4)
- Parametric CadQuery (Python) or FreeCAD (`.FCStd`) script generating the full cutaway STEP and STL assembly from the dimensions above.
- Cutaway engineering orthographic projections and renders for the main README.
