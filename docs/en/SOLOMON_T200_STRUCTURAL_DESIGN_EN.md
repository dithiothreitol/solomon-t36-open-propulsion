# SOLOMON-T200-EM Detailed 3D Mechanical and Structural Engineering Design

**Document ID:** `SOL-T200-STR-EN`  
**Version:** 1.5.0 (Open Reference Mechanical Design under `CERN-OHL-P v2`)  
**Polish Version:** [SOLOMON_T200_STRUCTURAL_DESIGN_PL.md](../pl/SOLOMON_T200_STRUCTURAL_DESIGN_PL.md)  
**Hardware License:** `CERN-OHL-P v2`  
**Documentation License:** `CC-BY-SA-4.0`

![SOLOMON-T200-EM Direct B-Rep 3D Cutaway Render](../assets/solomon_t200_em_3d_cutaway.png)

## 1. Mechanical Architecture and 3D CAD Deliverables

This specification provides the complete mechanical, structural, and assembly design for the TRL 5 to 9 buildable `200 kWe` modular thruster `SOLOMON-T200-EM` ([SOLOMON_T200_TRL_DESIGN_EN.md](SOLOMON_T200_TRL_DESIGN_EN.md)). Every structural load path, flange bolt pattern, cryogenic suspension strut, and mass center is verified numerically in [solver_t200_structural.py](../../sim/trl_flight_200kw/solver_t200_structural.py) and modeled directly as OpenCASCADE B-Rep solids in [cad/t200/](../../cad/t200/README.md).

- **B-Rep CAD Assemblies:** `cad/t200/exports/solomon_t200_em_full.step` (`2.20 MB`), `solomon_t200_em_cutaway.step` (`2.29 MB`), watertight STL meshes, and zero-server interactive WebGL cutaway viewer `cad/t200/viewer_t200_3d.html`.
- **Manufacturing BOM:** 22-item mechanical and propulsion bill of materials in [BOM_SOLOMON_T200_EM.csv](../t200/BOM_SOLOMON_T200_EM.csv) summing to `300.0 kg` (`1.50 kg/kWe`).
- **Open-Science Boundary:** In accordance with `CONTRIBUTING.md`, this package covers master reference geometry, verified load paths, fastener sizing, and manufacturing process classes. Shop-floor GD&T tolerance stack-ups and proprietary vacuum brazing furnace profiles remain with the executing fabrication partner.

![SOLOMON-T200-EM ISO Mechanical Assembly Drawing Sheet 1](../assets/t200_sheet1_assembly_cross_section.png)

## 2. Mass Properties, Center of Mass, and Inertia Tensor

Bottom-up integration of all 14 mechanical sub-assemblies yields exact spacecraft interface properties:

- **Total Thruster Pod Mass:** `300.0 kg` (`1.50 kg/kWe`, including `33.5 kg` aft-side 600 V SEB-safe SiC PPU pod and `22.5 kg` for `3x` TRL 9 `Air Liquide LPTC-NG` cryocoolers).
- **45 K Cryogenic Cold Mass:** `128.0 kg` (`4x` 2G HTS REBCO windings + machined flanged Ti-6Al-4V bobbins + inter-coil compression barrels + `12x M10` A286 tie-rods).
- **Axial Center of Mass (`z_CoM`):** `634.1 mm` aft of datum (`z = 0`), aligned within **`0.9 mm`** of the 4-point Ti-6Al-4V gimbal trunnion plane (`z_gimbal = 635.0 mm`), minimizing gimbal actuator torque during launch and thrust vectoring.
- **Principal Moments of Inertia (about CoM):** `I_xx = I_yy = 46.2 kg*m^2`, `I_zz = 13.1 kg*m^2`.

## 3. Verified Structural Load Cases and Safety Margins

![SOLOMON-T200-EM Structural Joint Details Sheet 2](../assets/t200_sheet2_structural_details.png)

All primary and cryogenic structures are verified against NASA GEVS heavy-lift launch limit loads (`8.4 g` axial, `4.0 g` lateral, yield factor `1.25`, ultimate factor `1.40`), `1.0 bar` external atmospheric pressure during terrestrial vacuum testing, `300 K -> 45 K` differential cryogenic contraction, `69.2 kN` inter-coil electromagnetic Lorentz attraction, and `1.2 MPa` (`1.5x MEOP`) coolant jacket proof pressure:

| Structural Subsystem | Governing Load Case | Computed Stress / Metric | Allowable / Limit | Verified Safety Margin |
| :--- | :--- | :--- | :--- | :---: |
| 4-Point Ti-6Al-4V Gimbal Trunnions (`4x` Ø22 mm pins) | `8.4 g` axial + `4.0 g` lateral launch (`1.15x` unbalance) | Pin double-shear `16.1 MPa`; bearing `34.8 MPa` | `508 MPa` shear yield (`Ti-6Al-4V`) | **`31.5x`** |
| Outer Ti-6Al-4V Cryostat Shell (`OD 590 mm`, `5 mm` wall) | Launch combined bending + axial compression (NASA SP-8007) | Peak axial stress `3.7 MPa` | SP-8007 knockdown buckling | **`212.9x`** |
| Outer Ti-6Al-4V Cryostat Vacuum Vessel | Ground vacuum test (`101.3 kPa` external atmospheric collapse) | External pressure `0.101 MPa` | Roark / SP-8007 collapse `0.93 MPa` | **`9.2x`** |
| `6x` G10-FR4 Cryogenic V-Truss Struts (`OD 28 / ID 23 mm`, `42 deg`) | Launch compression on `128 kg` cold mass + modal stiffness + `45 K` conduction | Stress `52.9 MPa`; `f_ax = 114.6 Hz`, `f_lat = 73.0 Hz`; `Q_45K = 0.26 W` | Euler column buckling; `f_1 > 55 Hz`; `Q <= 0.50 W` | **`6.4x` buckling** |
| `45 K` Inter-Coil Compression Barrel (`M2-M3`, `8 mm` Ti-6Al-4V) | `69.2 kN` axial Lorentz attraction seated full-face on bobbin flanges | Compressive stress `7.7 MPa` | NASA SP-8007 knockdown buckling | **`338x`** |
| `12x M10` A286 Cold-Mass Axial Tie-Rods | `10.0 kN` warm preload + `300 K -> 45 K` differential contraction on Ti-6Al-4V | Cold preload `14.5 kN/rod` (`250 MPa` tensile) | `690 MPa` yield (`A286`) | **`2.76x`** |
| `24x M10` A286 Bolted Vacuum End-Flanges | `20.0 kN/bolt` preload clamping Helicoflex metallic seal (`R = 296 mm`) | Total clamp `480 kN` vs `335 kN` seal seating load | `690 MPa` bolt yield; `>= 1.30x` clamp | **`2.00x` bolt / `1.43x` seal** |
| Brazed `0.8 MPa` Si3N4/Mo Coolant Jacket | `1.2 MPa` (`1.5x MEOP`) proof pressure (ASME / NASA-STD-5019) | Hoop stress `25.5 MPa` | `450 MPa` sintered Si3N4 strength | **`17.6x`** |

## 4. Key Mechanical Design Resolutions vs Earlier Concept CAD

1. **Elimination of Bobbin Flange Pinching:** All four 2G HTS REBCO windings (`M1` through `M4`) are encapsulated inside flanged Ti-6Al-4V machined bobbins (`8 to 10 mm` radial end-flanges). The `8 mm` M2-M3 compression barrel seats squarely across the full flange width, and `12x M10` A286 tie-rods contract more than Ti-6Al-4V during cooldown (`2.85e-3` vs `1.75e-3`), automatically maintaining positive clamping preload at `45 K`.
2. **Electrically Isolated 2-Phase ICRH Saddles:** Phase A (`0 / 180 deg`, `r = 93.0 to 97.5 mm`) and Phase B (`90 / 270 deg`, `r = 99.0 to 103.5 mm`) are physically separated in both radius (`1.5 mm` gap) and end-ring axial position (`15 mm` offset), eliminating inter-phase shorting while routing through two dedicated radial coaxial vacuum feedthrough ports on the cryostat shell.
3. **Hermetic Conical Transitions:** Both the `4 mm` sintered AlN ceramic liner and the stepped Ti-6Al-4V cryostat warm bore use continuous revolved conical transitions between Helicon, Choke, ICRH, and Nozzle diameters, eliminating disconnected floating cylinders.
4. **High-$D/t$ Tubular G10-FR4 Suspension:** Upgrading the six `42 deg` tangential V-truss suspension tubes to `OD 28 / ID 23 mm` simultaneously clears the launcher coupled-loads frequency floor (`f_lat = 73.0 Hz > 55 Hz`), achieves `6.4x` Euler buckling safety under `8.4 g / 4.0 g` launch loads, and holds `45 K` conductive heat leak to `0.26 W` via a `140 K` radiation-shield thermal strap intercept.
