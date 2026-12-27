# SOLOMON-T200-EM: Confirmed 2026 Experimental State of the Art and TRL-Grounded 200 kWe Flight-Buildable Thruster Design

**Document ID:** `SOL-T200-TRL-EN`  
**Version:** 1.4.0 (Flight-Buildable TRL 5 to 9 Engineering Bridge)  
**Hardware License:** `CERN-OHL-P v2`  
**Documentation License:** `CC-BY-SA-4.0`

![SOLOMON-T200-EM TRL-Grounded 200 kWe Flight-Buildable Thruster Dashboard](../assets/solomon_t200_buildable_design.png)

## 1. Executive Purpose: From Analytical Megawatt Study to Buildable Flight Hardware

The locked `SOLOMON-T36` baseline (`3.625 MWe` single unit, `15.0 MWe` crewed Mars vehicle `SOLOMON-15`) defines a long-term interplanetary reference architecture, while `SOLOMON-T36-LAB` (`3.0 kW`) provides a university benchtop entry point. Bridging the gap to a **real, buildable, full-power-qualifiable flight propulsion unit today (2026)** requires stripping away every unverified scaling leap:

1. **No 18x unverified plasma power scaling:** Ground the plasma core strictly inside the `80 to 200 kWe` argon regime experimentally demonstrated in Ad Astra `VX-200` and `VX-200SS`.
2. **No impossible ground-test vacuum chamber:** Keep argon mass flow in the `65 to 120 mg/s` range so the complete thruster can fire continuously at full power inside existing terrestrial facilities (NASA Glenn `VF-5` and Ad Astra `El Monstro`).
3. **No unflown 3.3 kV RHBD SiC or 1800 K CMC turbines:** Use a direct `600 V` DC bus with NASA/ESA heavy-ion SEB-derated `1700 V` SiC MOSFETs (`35.3%` voltage derating), `45 K` TRL 9 pulse-tube cryocoolers (`Air Liquide LPTC-NG` / `Thales`), TRL 6 `Ti-H2O` heat-pipe radiators (`420 K`), and either `ROSA` solar arrays (TRL 8 to 9) or `1180 K` Haynes 230 superalloy closed He-Xe Brayton conversion (TRL 6 to 7).

Every engineering number in this document is verified continuously by [solver_t200_buildable.py](../../sim/trl_flight_200kw/solver_t200_buildable.py).

## 2. Confirmed 2026 Experimental State of the Art (Evidence Matrix)

The table below compiles peer-reviewed hardware demonstrations and agency test results forming the empirical foundation of `SOLOMON-T200-EM`.

| Technology Domain | Confirmed Experimental Hardware and Results (2011 to 2026) | Demonstrated TRL | Direct Design Constraint Imposed on `SOLOMON-T200-EM` |
| :--- | :--- | :---: | :--- |
| Electrodeless RF magnetoplasma thruster | Ad Astra `VX-200` (`200 kW` Ar, `4900 +/- 300 s`, `72 +/- 9%` RF-to-jet, `5.7 to 5.8 N`, Longmier et al. 2011; nozzle efficiency `93 to 96%`, Olsen et al. 2015) and `VX-200SS` (**`88 hours` continuous firing at `80 kW`** in July 2021, upgrading toward `100 kW / 100 h`). | TRL 5 | Locks single-unit power to `100 kWe` continuous heritage / `200 kWe` nominal peak with an explicit `4%` neutral/CEX utilization derating. |
| High-power EP comparison benchmarks | UMich/NASA/AFRL `X3` nested Hall thruster (`102 kW`, `5.4 N`, `54 to 67%`, `1800 to 2650 s` Xe in NASA VF-5); IRS Stuttgart `SX3` AF-MPDT (`100 kW` with HTS coil); Tohoku Univ. `1 to 6 kW` Ar helicon (`~20%`, Takahashi 2021); UC3M/SENER `HIPATIA / HPT05M` (`450 W`). | TRL 4 to 6 | Confirms `100 to 200 kWe` is the realistic modular building block for near-term high-power EP; electrodeless argon avoids xenon cost and hollow-cathode/wall erosion above `3000 s`. |
| Spaceflight 2G HTS REBCO magnets | Zenno Astronautics HTS coils flown in orbit on Impulse *Mira* and Portal *Starburst-1* (2024 to 2026, Faraday Factory REBCO tape); Paihau-Robinson Research Institute and IRS Stuttgart conduction-cooled propulsion REBCO coils. | TRL 7 to 8 | Locks single commercial `12 mm` REBCO tape + `150 um` Cu stabilizer at `350 A`, `45 K`, peak `3.06 T` (`I/Ic = 31%`), eliminating liquid-helium baths. |
| Spaceflight `40 to 50 K` cryocoolers | Air Liquide `LPTC / LPTC-NG` (`3 to 6 W @ 50 K`, `160 to 300 W` input, `4 to 8 kg`, Metop-SG / MTG), Thales Cryogenics (`3 to 6 W @ 50 K`), Northrop Grumman HEC (`~8.3 kg`), Sunpower `CryoTel-S` (`230+` launches). | TRL 9 | Caps 45 K cryostat heat leak at `<= 4.0 W` so `2 active + 1 spare` TRL 9 `LPTC-NG` pulse-tube coolers provide `9.0 W` lift (`2.25x` margin). |
| Space SiC MOSFET radiation derating | NASA NEPP and ESA heavy-ion test campaigns show commercial `1200 V` and `1700 V` SiC MOSFETs suffer destructive Single-Event Burnout (SEB) above `30 to 50%` of rated `V_DS` (`LET >= 15 to 40 MeV*cm^2/mg`). | TRL 6 | Eliminates unflown `10 kV` series-stacked `3.3 kV` SiC LLC stages; locks direct **`600 V` DC bus** feeding `N+2` `1700 V` SiC Class-DE ZVS inverters (`35.3%` derating). |
| Sintered AlN / Si3N4 and active metal brazing | Vacuum brazing (`850 to 980 C`, `<= 1e-3 Pa`) of AlN and Si3N4 to Mo compliant interlayers and Ti-6Al-4V using `Ag-Cu-Ti` filler demonstrated across `-40 C` to `600 C+` thermal cycling; neutron phonon degradation quantified by Snead (2005) and Yano. | TRL 6 to 7 | At `200 kWe`, peak liner heat flux drops to `60.7 kW/m^2` (`4.6x` gentler than `3.625 MWe`), giving `T_AlN = 461 K` BOL (`SF = 167x`) and `472 K` (`SF = 25.0x`) even at `-85%` neutron saturation. |
| Space heat-pipe radiators | NASA GRC / Advanced Cooling Technologies (ACT) Titanium-Water heat-pipe radiators (`400 to 510 K`, **`2.01 to 2.28 kg/m^2`** demonstrated, additive CP-Ti `2.13 kg/m^2`); Inconel-718 / alkali-metal potassium heat pipes (`700 to 800 K`, **`3.80 kg/m^2`** TVAC tested). | TRL 6 to 7 | Rejects all `34.0 kWth` thruster waste heat at `420 K` with `12.9 m^2` (`28.3 kg`) of `Ti-H2O` panels, avoiding high-temperature alkali-metal thruster loops. |
| Space nuclear Brayton superalloys | NASA Prometheus / JIMO and Fission Surface Power (FSP) heritage confirms **Haynes 230** / Inconel 617 superalloy He-Xe Closed Brayton cycles at **`1150 to 1200 K`** (thousands of hours BRU test database); temperatures `>= 1400 K` exceed superalloy creep limits. | TRL 6 to 7 | Option B NEP mission uses a strictly TRL 6 to 7 **`1180 K` Haynes 230** He-Xe Brayton (`4.50 MWth -> 1.32 MWe`, `29.4%` net efficiency, `508 m^2` radiators at `521 K`). |
| Zero Boil-Off (ZBO) cryogenic argon storage | NASA CFMPP / Creare `90 K / 150 W` Reverse Turbo-Brayton (RTB) cryocooler (`0.4 kg/W`, `8 W/W`, TRL 5 to 6 in 2024 to 2025) paired with load-bearing MLI; liquid argon (`87.3 K`) used directly as test simulant. | TRL 5 to 6 | Enables multi-year Zero Boil-Off storage of `6.5 to 30 t` liquid argon propellant on both SEP and NEP vehicles. |
| Existing ground qualification chambers | NASA Glenn `VF-5` (`4.6 m dia x 18.3 m`, `700,000 to 1,750,000+ L/s` Xe/Ar 6 K cryopanels) and Ad Astra `El Monstro` (`150 m^3`, `< 1e-3 Pa` at `107 mg/s` Ar). | TRL 9 | `SOLOMON-T200-EM` operates at `66.7 mg/s` (`100 kWe`) to `119.7 mg/s` (`200 kWe`), yielding `P_bg = 3.16e-3 to 5.66e-3 Pa` (`lambda_CEX = 2.92 to 1.62 m`) inside NASA `VF-5` today. |

## 3. Complete Engineering Specification of `SOLOMON-T200-EM` (200 kWe Modular Unit)

### 3.1 45 K Conduction-Cooled 2G HTS REBCO Magnet Assembly

Four series-connected solenoids wound from single commercial `12 mm` wide 2G HTS REBCO tape (`100 um` tape + `150 um` OFHC Cu co-wind + `20 um` Kapton, total `0.27 mm` thickness, `2.28 mm^2` Cu stabilizer) operating at `I_op = 350 A` and `45 K`:

| Coil | Axial Center `z_c` [mm] | Length [mm] | Winding ID / OD [mm] | Turns (`350 A`) | On-Axis `B_z` [T] | Winding Fill |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `M1_Helicon` | `220` | `180` | `230 / 270` | `230` | `0.57` | `21%` |
| `M2_Choke` | `560` | `200` | `210 / 350` | `2200` | `3.06` | `51%` |
| `M3_ICRH` | `870` | `320` | `250 / 330` | `1280` | `1.63` | `35%` |
| `M4_Nozzle` | `1160` | `160` | `320 / 370` | `240` | `0.59` | `20%` |

- **Magnetic topology:** Upstream `3.06 T` magnetic choke to `1.63 T` monotonic ICRH beach (`mirror ratio = 1.88`, `f_ci(Ar+) = 0.625 MHz`, strictly monotonic field decay after `z = 580 mm`).
- **Electromagnetic and quench verification:** Peak `I / I_c(45 K) = 31.0%`; exact filament Newton 3rd law residual `sum(F_z) = 0.000 kN`; peak inter-coil axial load `69.2 kN` carried by a 45 K Ti-6Al-4V compression ring; exact coupled 4-coil series inductance `L_tot = 1.40 H`, stored energy `E_mag = 85.9 kJ`; center-tap grounded `2.0 Ohm` dump resistor limits peak voltage to `+/- 350 V` and adiabatic hotspot temperature to `89.9 K` (`80 ms` detection delay).
- **Cryogenics:** Total `45 K` thermal load `4.00 W` (`0.50 W` radiation + `0.90 W` G10 struts + `1.35 W` single `350 A` HTS current-lead pair + `1.25 W` margin) vs `9.0 W` cooling capacity from `2 active + 1 spare` TRL 9 `Air Liquide LPTC-NG` pulse-tube coolers (`2.25x` margin). Total magnet + cryostat + 3 cryocoolers mass: `166.9 kg`.

### 3.2 Radiation-Safe 600 V SiC PPU, Ceramic Liner, and Hardware Mass Rollup

- **Power Processing Unit (PPU):** Eliminates the unflown `10 kV` `3.3 kV`-SiC LLC converter by operating directly from a `600 V` DC bus (`333 A` nominal) via `N+2` parallel modular `1700 V` SiC MOSFET Class-DE ZVS RF inverters (`1.36 MHz` Helicon stage + two-phase quadrature `0.625 MHz` ICRH stage). Voltage derating is `600 / 1700 = 35.3%`, compliant with NASA NEPP / ESA `<= 50%` heavy-ion SEB limits. Combined PPU efficiency is `93.5%` (`13.0 kW` waste heat at `200 kWe`).
- **AlN Liner and Thermal Control:** `4 mm` sintered AlN bore (`136 mm` ID Helicon, `156 mm` ID ICRH) protected by a `24-bar` Mo/W Faraday shield (`< 0.03 mm` sputtering over `25,000 h`) and active-metal-brazed (`Ag-Cu-Ti` + Mo compliant interlayer) to a low-pressure `0.8 MPa` helium / single-phase cooling jacket tied to a `420 K` TRL 6 `Ti-H2O` heat-pipe radiator (`12.9 m^2`, `28.3 kg`). Peak liner heat flux is `60.7 kW/m^2`: BOL `T_AlN = 461 K` (`SF = 167x`), and even at `-85%` Snead/Yano neutron saturation (`k = 18 W/(m*K)`), `T_AlN = 472 K` (`SF = 25.0x`, `1078 K` below sublimation).
- **Unit Dry Mass Rollup (per 200 kWe module):** Magnet + cryostat + 3x LPTC-NG coolers (`166.9 kg`) + brazed AlN / Faraday shield / RF antennas (`28.0 kg`) + 600 V SiC Class-DE PPU (`42.0 kg`) + Ti-6Al-4V gimbal, propellant vaporizer, Coriolis flow meter, and valves (`24.0 kg`) = `260.9 kg` raw -> **`300.0 kg` with 15% engineering margin (`1.50 kg/kWe`)**.

### 3.3 Verified Operating Envelope and NASA VF-5 Ground Qualification

| Operating Mode | Bus Power [kWe] | Effective `Isp` [s] | Thrust [N] | Argon Flow [mg/s] | RF-to-Jet Eff. [%] | System Eff. [%] | `3*r_L` Wall Gap [mm] | NASA VF-5 `P_bg` [Pa] | VF-5 CEX `mfp` [m] |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Endurance Heritage (`VX-200SS`) | `100` | `4500` | `2.94` | `66.7` | `70.8%` | `64.9%` | `+17.3` | `3.16e-3` | `2.92` |
| Nominal Flight Cruise (`VX-200`) | `200` | `4800` | `5.63` | `119.7` | `71.6%` | `66.3%` | `+14.8` | `5.66e-3` | `1.62` |
| High-Thrust Maneuver | `200` | `2500` | `8.93` | `364.2` | `59.1%` | `54.7%` | `+34.1` | `1.72e-2` | `0.53` |

## 4. Closed 2026-TRL Modular Flight Missions (Zero Unproven Power Cores)

Because `SOLOMON-T200-EM` is a self-contained `200 kWe` modular building block on a `600 V` DC bus, identical qualified thruster pods serve both near-term solar-electric and mid-term superalloy nuclear-electric missions:

| Mission Architecture | Power Source (TRL 6 to 9) | Thruster Cluster | Ship Dry Mass [t] | Delivered Payload [t] | Loaded Liquid Ar [t] | Initial Mass [t] | Verified Transfer Time | Unused Ar Reserve |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Option A (2027 to 2030): Cislunar SEP Cargo Tug** (`LEO/GTO -> Lunar NRHO`, `dV = 5.5 km/s`) | `400 kWe` `ROSA` solar (`150 W/kg`, TRL 8 to 9) + `Ti-H2O` radiators + Creare `90 K` ZBO | `2x T200-EM` (`11.3 N` @ `4800 s`) | `5.2 t` | **`20.0 t`** | `6.5 t` | `31.7 t` | **`169 days`** | `+3.00 t` |
| **Option B (2032 to 2036): Mars NEP Heavy Cargo** (`Earth HEEO -> Mars 1-Sol HEMO`, `DOP853` rendezvous) | `4.50 MWth` HALEU + **TRL 6 to 7 Haynes 230 `1180 K` He-Xe Brayton** (`1.32 MWe` net, `29.4%`, two-zone `508 m^2` radiator: `680 -> 520 K` alkali-metal `Inconel-K` + `520 -> 465 K` `Ti-H2O`) | `5 active + 1 spare` (`28.1 N` @ `4800 s`) | `24.5 t` | **`45.0 t`** | `30.0 t` | `99.5 t` | **`332 days`** | `+11.35 t` |

## 5. Phased Hardware Realization Roadmap (2026 to 2032)

1. **Phase 1 (Months 1 to 12, Benchtop and RF/VNA Qualification):** Execute `SOLOMON-T36-LAB` (`3 kW`, [SOP_SOLOMON_LAB_3KW.md](../testbed/SOP_SOLOMON_LAB_3KW.md)), NanoVNA antenna/L-match measurements, and 3D OpenFOAM/openEMS/ElmerFEM cross-checks (GitHub Issues `#1` through `#5`).
2. **Phase 2 (Months 12 to 30, Engineering Model `SOLOMON-T200-EM` Build):** Procure commercial `12 mm` REBCO coils (Faraday Factory / Robinson heritage) with 2x `LPTC-NG` coolers, vacuum-brazed `AlN/Mo/Ti` bore (`4 mm`), and `600 V` SEB-derated `1700 V` SiC Class-DE modules; execute `100 kWe / 100-hour` steady-state and `200 kWe` peak qualification in NASA Glenn `VF-5` or Ad Astra `El Monstro`.
3. **Phase 3 (2029 to 2032, Orbital Demonstration and Commercial Cislunar Tug):** Launch `1x` or `2x SOLOMON-T200-EM` pods on a `200 to 400 kWe` `ROSA` solar-electric tug with a Creare `90 K` ZBO liquid argon tank, accumulating `10,000+ hours` of in-space flight heritage before clustering `6x` identical pods onto a `1.2 MWe` Haynes 230 Mars cargo NEP vehicle.
