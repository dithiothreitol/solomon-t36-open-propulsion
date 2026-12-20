# SOLOMON-T36 Open Critical Design Review Package (CDR v1.0)

**Document ID:** `SOL-CDR-V1-EN`  
**Polish Version:** [CDR_PACKAGE_V1_PL.md](../pl/CDR_PACKAGE_V1_PL.md)  
**Baseline Configuration:** `SOLOMON-T36` (3.625 MWe flight thruster) and `SOLOMON-T36-LAB` (3.0 kW university benchtop demonstrator)  
**Hardware License:** CERN Open Hardware Licence Version 2 - Permissive (`CERN-OHL-P v2`)  
**Documentation License:** Creative Commons Attribution-ShareAlike 4.0 International (`CC-BY-SA-4.0`)

---

## 1. Executive Summary and Open-Science Boundary

This Critical Design Review (CDR) package consolidates the locked engineering baseline of the `SOLOMON-T36` electrodeless variable-specific-impulse magnetoplasma thruster and delivers a complete, buildable 1 to 5 kW (3.0 kW nominal) university laboratory demonstrator (`SOLOMON-T36-LAB`). Every numerical figure in this document is traced directly to executable, CI-verified physics scripts in `sim/`, Pre-CDR finite-element and circuit solvers in `sim/multiphysics/`, and zero-interference parametric B-Rep CAD assemblies in `cad/`.

The flight-baseline architecture remains locked to the Mars-only liquid argon mission (`SOLOMON-15`, 15.0 MWe closed He-Xe Brayton nuclear-electric transfer vehicle using four active `SOLOMON-T36` units drawing 14.50 MWe plus one hot spare, 162.4 t dry mass, 278 t liquid argon propellant, 440.4 t HEEO departure mass, 364-day round trip to a 1-Sol High Elliptical Mars Orbit with 11.5 t unused argon reserve). All materials and physical mechanisms are restricted to 2026 demonstrated hardware: HALEU fast fission, 2G HTS REBCO tape at 40 K, sintered AlN and Si3N4 ceramics cooled by 2.5 MPa helium, and 3.3 kV / 1700 V SiC MOSFET power electronics.

### Engineering Maturity Scope (Pre-CDR Open Reference Baseline)

In formal spaceflight reviews (NASA NPR 7120.5 and ECSS-E-ST-10), flight Critical Design Review closure requires frozen GD&T shop drawings and test data from Engineering Model hardware. Because no vacuum-chamber measurements have yet been collected for `SOLOMON-T36` or `SOLOMON-T36-LAB`, this document represents an **Analytical Open Reference Design and Pre-CDR Baseline** (Phase A / early Phase B maturity). Detailed model fidelity boundaries, blind V&V benchmarks against published `VX-200` and helicon chamber data, and open unknowns are tracked in [MODEL_FIDELITY_AND_VALIDATION_EN.md](MODEL_FIDELITY_AND_VALIDATION_EN.md).

### Open-Science and Export-Control Scope

In accordance with `CONTRIBUTING.md` and `CERN-OHL-P v2`, all drawings, CAD assemblies, and interface documents in this package represent fundamental open aerospace engineering at the master envelope, subsystem interface, and non-dimensional validation level. This package deliberately excludes flight manufacturing shop drawings, proprietary braze furnace recipes, radiation-hardened avionics schematics, and restricted nuclear reactor fuel specifications.

---

## 2. Flight-Baseline Interface Control Document (ICD: `SOL-CDR-ICD-001`)

![SOLOMON-T36 Open CDR Master Envelope and Interface Control Drawing](../assets/cdr_sheet1_solomon_t36_envelope.png)

### 2.1 Master Dimensional Envelope and Pre-CDR Refinements

All 26 axisymmetric flight components in `cad/exports/solomon_t36_assembly.step` are verified for zero solid interferences by `cad/verify_cad_geometry.py`. The CDR v1.0 baseline locks four refinements established during Pre-CDR v0.6 multi-physics verification (`docs/en/PRE_CDR_MULTIPHYSICS_EN.md`):

1. **Stepped 380 K cryostat warm bore:** Inner bore diameters are stepped axially at 390 mm (Helicon), 290 mm (Choke), 430 mm (ICRH), and 610 mm (Nozzle) to maintain at least 15 mm of radial vacuum and MLI clearance around all four 40 K HTS coils.
2. **24-bar Mo/W Faraday shield:** Bar width is locked at 18 mm with 15.2 mm axial slots (54% optical shadow) at $R = 126\text{ to }128\text{ mm}$, yielding 98.0% rotating $B_\perp$ transmission at 704 kHz while suppressing capacitive RF electric fields on the AlN wall by 87.8%.
3. **Ag-plated OFHC copper warm-bore RF shield:** A 0.5 mm silver-plated OFHC copper liner bonded inside the ICRH warm bore ($R = 214.5\text{ to }215.0\text{ mm}$) reduces 704 kHz RF eddy losses from 2.77 kW (bare Ti-6Al-4V) to 0.48 kW in the 2D multi-physics EM model (0.30 kW analytical baseline).
4. **40 K Ti-6Al-4V inter-coil compression barrel:** Placed between C2 and C3 ($z = 1110\text{ to }1240\text{ mm}$, ID 456 mm, OD 468 mm, 6 mm wall) to carry the 147.7 kN axial Lorentz load at 28.1 MPa peak clamped von Mises stress (safety factor 40.9 against 1150 MPa 40 K yield; NASA SP-8007 knockdown buckling load 12.0 MN, safety factor 73).

### 2.2 Ship-to-Thruster Interface Control Matrix (Per Active Unit)

| Interface ID | Subsystem | Mechanical / Fluid / Electrical Specification | Rated Operating Point | Safety Margin / Redundancy |
| :--- | :--- | :--- | :--- | :--- |
| `IF-01` | High-Voltage DC Power Bus | 10 kV DC main ship bus into modular 50 kHz LLC DC-DC (4-series 3.3 kV SiC primary, 800 V output, 0.33% ripple) feeding 703.8 kHz 1700 V SiC ZVS RF inverters and 2.0 MHz Helicon driver | 3.625 MWe input (362.5 A at 10 kV); 94.65% combined PPU efficiency; SiC $T_j = 121.2^\circ\text{C}$ | `N+2` hot-swappable SiC inverter modules; 2.1x voltage derating at 800 V; ZVS turn-on at $V_{ds} = 0\text{ V}$ |
| `IF-02` | High-Temperature He Liner Loop | 2.5 MPa pressurized helium entering 240 axial Si3N4 micro-channels ($3.5 \times 4.0\text{ mm}$, bonded to 5 mm AlN liner) tied to 580 K ship radiator loop | 0.42 kg/s He per thruster (260 kW design heat load); 520 K inlet to 640 K outlet; 11.2 kWe blower power | $T_{\text{AlN,max}} = 690.5\text{ K}$ (vs 1550 K sublimation); flexural SF = 24.2; 500-cycle braze qualification |
| `IF-03` | Low-Temperature PPU and Bore Loop | 375 K liquid coolant loop serving SiC cold plates, RF matching network, and 380 K cryostat warm-bore liner | 0.35 MWth/unit (1.40 MWth ship total across 835 m2 radiator loop) | Dual redundant circulation pumps; warm-bore RF eddy load held to 0.48 kW |
| `IF-04` | Liquid Argon Propellant Feed | Vacuum-jacketed 87 K liquid argon manifold feeding cryogenic vaporizer and upstream W-25Re swirl injector ($z = -120\text{ to }150\text{ mm}$) | 2.51 g/s (4500 s outbound, 110.7 N); 2.07 g/s (5000 s return, 101.5 N); 5.04 g/s (3000 s high thrust, 148.4 N) | Dual-seat latching cryogenic solenoid valves; Coriolis mass flow telemetry |
| `IF-05` | Structural Gimbal Mount | Four-point Ti-6Al-4V trunnion ring mounted at thruster center of gravity ($z = 1180\text{ mm}$, $R = 460\text{ to }495\text{ mm}$) with $\pm 5^\circ$ dual-axis thrust vector control | Supports 2159 kg unit mass (including 10% thruster-level mass margin) and up to 148.4 N continuous thrust | Qualified to 8.4 g axial and 4.0 g lateral launch envelope (yield SF > 2.0) |
| `IF-06` | Quench Protection and Interlocks | Series-connected 600 A 40 K HTS circuit ($L_{\text{tot}} = 3.08\text{ H}$, stored energy 0.55 MJ) connected to external 2.5 Ohm center-tap grounded dump resistor | $\pm 750\text{ V}$ peak to ground; decay constant $\tau = 1.23\text{ s}$; 50 ms detection + breaker latency | NIST 1D quench hotspot 80.0 K nominal; 132.4 K under 200 ms worst-case Cu-only fault (< 200 K limit) |
| `IF-07` | Cryogenic 40 K / 120 K Thermal Bus | Dual-stage pulse-tube cryocoolers connected via flexible OFHC copper thermal straps to 40 K coil cold mass and 120 K Al-6061 radiation shield | 7.51 W heat load at 40 K (4.0x capacity margin); 87.6 W at 120 K (1.7x margin) | `N+1` redundant cryocooler cold heads per thruster pod |

### 2.3 HTS Magnet Winding Summary (Per Thruster Unit)

| Coil | Axial Center $z_c$ [mm] | Winding ID / OD [mm] | Turns (600 A 2-in-hand REBCO) | On-Axis $B_z$ [T] | Axial Lorentz Force $F_z$ [kN] | Peak Conductor $I/I_c$ (40 K) | Conductor Mass [kg] |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| C1 (Helicon) | 350 | 440 / 480 | 425 | 0.635 | +41.8 | 19% | 29.4 |
| C2 (Choke) | 950 | 360 / 470 | 2333 | 3.629 | +147.7 | 33% | 145.4 |
| C3 (ICRH Beach) | 1520 | 460 / 520 | 1533 | 1.831 | -138.6 | 22% | 112.8 |
| C4 (Nozzle) | 2120 | 680 / 730 | 433 | 0.640 | -50.9 | 22% | 45.8 |
| **Total / System** | **2280 mm cryostat** | **920 mm outer OD** | **Series, $L = 3.08\text{ H}$** | **Mirror = 1.98** | **Sum = 0.00 kN** | **Max 33%** | **333.4 kg (623 kg w/ cryo)** |

---

## 3. Failure Modes, Effects, and Criticality Analysis (FMEA)

The `SOLOMON-15` propulsion bay enforces zero single-point mission-loss failures through a 4-active plus 1-hot-spare thruster cluster, `N+2` modular PPU cards, and isolated per-unit quench and cooling loops.

| ID | Failure Mode | Local Effect | Mission Effect | Sev | Prob | Detection Method and Latency | Automated Safing and Mitigation |
| :--- | :--- | :--- | :--- | :---: | :---: | :--- | :--- |
| `FM-01` | HTS REBCO coil local normal zone (quench) | Rapid local Joule heating inside 40 K winding pack | Loss of 1 thruster if unprotected; safe energy dump if mitigated | High | Low | Co-wound voltage tap bridge ($\Delta V > 100\text{ mV}$ for 20 ms) + fiber Bragg grating | Open IGBT DC breaker within 50 ms; discharge 0.55 MJ into 2.5 Ohm center-tap resistor ($\pm 750\text{ V}$, hotspot 132.4 K worst case); bring hot spare thruster #5 online |
| `FM-02` | Si3N4/AlN 2.5 MPa He micro-channel leak into vacuum | Loss of ceramic cooling pressure and vacuum degradation in RF cavity | Forced shutdown of affected thruster unit | High | Low | Loop pressure transducer ($dp/dt$) + differential mass flow sensors (< 100 ms) | Ramp down RF power in 10 ms; close thruster He isolation valves; transfer thrust allocation to hot spare #5 |
| `FM-03` | AlN/Si3N4 Ti-Cu-Ag braze joint thermal fatigue crack | Local interfacial debonding under 96.6 MPa CTE stress (Pre-CDR WP-4 finding) | Elevated local AlN temperature or He micro-seepage | Med | Med | Distributed IR optical pyrometer on ceramic outer shroud + He leak detector | Mitigated by mandatory 500-cycle qualification test (`QT-01`), compliant Cu-Mo-Cu interlayer evaluation, and controlled 20 K/min power ramp rates |
| `FM-04` | Single 1700 V SiC MOSFET half-bridge short in 704 kHz inverter | Over-current in affected PPU RF sub-module | Temporary 8 to 12% RF power dip on one thruster | Med | Med | Desaturation gate driver fault (< 2 us) + DC-link Rogowski coil | Isolate faulted RF module via solid-state DC contactor; re-tune vacuum variable capacitor L-match; seamlessly engage `N+2` hot-standby SiC module |
| `FM-05` | Vacuum RF arc or multipactor across ICRH antenna or Faraday shield | Reflected RF power spike ($VSWR > 3$) and localized strap erosion | Transient plasma extinction | Med | Med | Directional coupler reflected-power trip (< 5 us) + optical arc photodiode | Blank SiC gate drive for 50 ms to quench arc; soft-restart RF power over 500 ms; 24-bar Mo/W Faraday shield suppresses plasma-facing $E$-field by 87.8% |
| `FM-06` | Liquid argon cryo-valve jam (closed or stuck open) | Propellant starvation or un-throttled cold argon venting | Loss of 1 thruster unit or propellant reserve leak | High | Low | Coriolis flow meter mismatch + chamber pressure sensor (< 200 ms) | Series-redundant dual-seat latching cryo solenoid upstream of proportional valve isolates stuck-open fault; spare thruster #5 compensates thrust |
| `FM-07` | 40 K pulse-tube cryocooler cold-head failure | Gradual temperature rise of HTS coil thermal bus above 42 K | Reduced $I_c$ margin if unmitigated | Med | Low | Cernox silicon diode thermometers on all 4 coil bobbins | Switch thermal bus to `N+1` redundant cryocooler cold head; 4.0x baseline heat-load margin maintains coil temperature below 40 K |
| `FM-08` | Gimbal actuator mechanical jam | Thruster locked at off-nominal thrust vector angle ($\le 5^\circ$) | Uncompensated pitch or yaw disturbance torque | Med | Low | Resolver position feedback + spacecraft IMU angular rate error | Trim thrust vector using opposing three active thrusters and/or shut down jammed unit while engaging hot spare #5 |

---

## 4. Qualification and Acceptance Test Plan (QTP / ATP)

Prior to committing to full-scale flight hardware fabrication, every critical subsystem must clear the six quantitative qualification gates below.

| Test ID | Article Under Test | Test Environment and Load Profile | Quantitative Pass Criteria | Pre-CDR / Stage Link |
| :--- | :--- | :--- | :--- | :--- |
| `QT-01` | Bonded AlN/Si3N4 He micro-channel coupon and full-length sector | 500 thermal cycles from 300 K to 700 K under 2.5 MPa internal He pressure with $277\text{ kW/m}^2$ radiative/electron-beam surface heat flux | Zero acoustic-emission delamination; He mass-spectrometer leak rate $< 1.0 \times 10^{-8}\text{ Pa}\cdot\text{m}^3/\text{s}$; post-test ultrasonic C-scan > 98% bond area | Resolves 96.6 MPa CTE stress from WP-4 (`solver_cht_he_aln.py`) |
| `QT-02` | 40 K HTS 4-coil series cold mass (C1 to C4 + Ti-6Al-4V barrel) | Vacuum cryostat at 40 K; energize to 660 A (110% qualification current); trigger heater-induced quench on C2 choke coil at 600 A | Peak dump voltage within $\pm 750\text{ V}$ to ground; hotspot temperature < 165 K; zero Ti barrel yielding (strain < 0.05%); zero degradation of $I_c$ after 10 quench dumps | Verified by Stage 2 and WP-2 (`solver_quench_buckling.py`) |
| `QT-03` | ICRH 2-phase antenna, 24-bar Mo/W Faraday shield, and Ag/Cu warm bore | High vacuum ($< 10^{-4}\text{ Pa}$); 15 kV RMS RF hipot at 704 kHz and 2.0 MHz; vector network analyzer transmission test | Zero breakdown or multipactor over 10 hours; measured $B_\perp$ transmission $\ge 95\%$ across Faraday shield; warm-bore calorimetric eddy loss $\le 0.60\text{ kW}$ | Verified by Stage 3 and WP-3 (`solver_em_icrh.py`) |
| `QT-04` | Full thruster structural qualification unit on 4-point Ti gimbal | 3-axis electrodynamic shaker: 8.4 g axial, 4.0 g lateral quasi-static sine burst + 5 to 2000 Hz random vibration (14.1 gRMS) | First structural eigenmode > 35 Hz; zero ceramic liner cracking; coil alignment shift < 0.25 mm | Verified by Stage 2/5 structural budgets |
| `QT-05` | Modular 3.625 MWe SiC PPU (10 kV LLC + 704 kHz ZVS RF bridge) | Thermal vacuum plate at 375 K coolant inlet; continuous 100-hour burn-in at 3.625 MWe into 50 Ohm water-cooled dummy load + N+2 failover test | Combined efficiency $\ge 94.0\%$; 800 V DC-link ripple < 1.0%; SiC junction temperature $\le 125^\circ\text{C}$; module failover transient < 20 ms | Verified by WP-3 SPICE (`solver_spice_ppu.py`) |
| `QT-06` | `SOLOMON-T36-LAB` 3 kW subscale plasma thruster | University vacuum chamber ($4000\text{ L/s}$ pumping, $p_{\text{bg}} < 0.05\text{ Pa}$); 1 to 5 kW argon firing with Langmuir, B-dot, and thrust-stand diagnostics | Verified mirror ratio $1.95 \pm 0.05$; measured thrust $36 \pm 5\text{ mN}$ at 3.0 kW / 85 sccm Ar; confirmed magnetic nozzle detachment via 3-axis B-dot probe | Verified by `sim/testbed/solver_lab_3kw.py` |

---

## 5. Subscale University Benchtop Testbed (`SOLOMON-T36-LAB`, 1 to 5 kW)

To enable immediate, low-cost experimental validation of the `SOLOMON-T36` upstream magnetic choke, monotonic magnetic beach, and open magnetic nozzle physics in standard university electric propulsion laboratories, CDR v1.0 provides a complete open-hardware 3.0 kW nominal (1 to 5 kW tunable) benchtop demonstrator.

![SOLOMON-T36-LAB 3 kW University Benchtop Assembly and Magnetic Profile](../assets/cdr_sheet2_lab_3kw_testbed.png)

### 5.1 Non-Dimensional Scaling Bridge to Flight Baseline

| Engineering Parameter | `SOLOMON-T36` Flight Baseline | `SOLOMON-T36-LAB` 3 kW Testbed | Physical Validation Objective |
| :--- | :---: | :---: | :--- |
| RF Plasma Input Power | 3.625 MWe (Helicon + ICRH) | 3.0 kW nominal (1 to 5 kW Helicon) | Demonstrates high-density argon Helicon ionization and RF matching |
| Magnetic Mirror Ratio ($B_{\text{choke}} / B_{\text{beach}}$) | 1.98 (3.63 T / 1.83 T) | 1.95 (221.5 mT / 113.5 mT) | Reproduces exact axial choke-to-beach confinement topology |
| Post-Choke Magnetic Field Gradient | Monotonic decay (`True`) | Monotonic decay (`True`) | Validates smooth ambipolar ion acceleration without magnetic trapping |
| Choke Plasma-to-Wall Radial Gap | 33.6 mm (in 160 mm ID AlN) | 20.3 mm (in 60 mm ID quartz/AlN) | Prevents wall sputtering and neutral recycling at the magnetic throat |
| Helicon Frequency and Matched Antenna Length | 2.0 MHz / 140 mm | 13.56 MHz ISM / 120 mm | Verifies $m = +1$ Helicon dispersion matching using commercial ISM hardware |
| Solid-State SiC RF Inverter Efficiency | 96.95% (703.8 kHz ZVS) | 94.8% (13.56 MHz Class-DE) | Validates high-efficiency SiC MOSFET RF drive into time-varying plasma load |
| Propellant Flow and Measured Thrust | 2.51 g/s Ar -> 110.7 N (4500 s) | 2.53 mg/s (85 sccm) Ar -> 36.0 mN (1452 s) | Produces clear > 30 mN signal on standard inverted-pendulum thrust stand |

### 5.2 Water-Cooled Copper Coil Schedule and Thermal Balance

All three solenoids (`L1_Helicon`, `L2_Choke`, `L3_Beach`) are wound onto a non-magnetic G10-FR4 bobbin sleeve (82 mm ID, 88 mm OD) using standard Class-H (200 C) enameled 10 AWG ($6.0\text{ mm}^2$) OFHC copper magnet wire sandwiched between machined copper pancake chill plates.

| Coil ID | Axial Center $z_c$ [mm] | Winding Length [mm] | ID / OD [mm] | Turns / Current | DC Voltage / Power | Copper Mass [kg] | On-Axis $B_z$ [mT] |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `L1_Helicon` | 95 | 110 | 96 / 144 | 110 turns @ 16 A | 2.2 V / 0.04 kW | 2.2 | 42.8 |
| `L2_Choke` | 225 | 80 | 90 / 190 | 325 turns @ 80 A | 38.1 V / 3.05 kW | 7.7 | 221.5 |
| `L3_Beach` | 355 | 100 | 104 / 176 | 195 turns @ 60 A | 17.2 V / 1.03 kW | 4.6 | 113.5 |
| **Total** | **3 coils** | **460 mm flange-to-exit** | **220 mm Al shroud** | **3 programmable supplies** | **4.11 kW DC** | **14.5 kg** | **Mirror = 1.95** |

A standard 5 kW laboratory recirculating water chiller delivering 6.0 L/min (0.10 kg/s) removes the full 4.11 kW coil dissipation with a bulk water temperature rise of 9.8 K. The 60 mm ID by 66 mm OD fused quartz discharge tube (upgradable to sintered AlN for 5 kW continuous runs) experiences $11.4\text{ kW/m}^2$ average wall heat flux and reaches a peak wall temperature of 380 K (well below the 600 K thermal envelope).

### 5.3 Vacuum Chamber Pumping Audit and Plume Diagnostics

Operating at 85 sccm (2.53 mg/s) argon produces a gas throughput of $0.1436\text{ Pa}\cdot\text{m}^3/\text{s}$. Mounted on an ISO-K 250 / DN250 chamber port backed by a standard university 4000 L/s ($4.0\text{ m}^3/\text{s}$) cryogenic or turbomolecular pump stack, equilibrium background pressure stabilizes at 0.0359 Pa ($2.69 \times 10^{-4}\text{ Torr}$). At 42 eV argon exhaust energy, the $\text{Ar}^+$-Ar charge-exchange (CEX) mean free path is 0.29 m, leaving sufficient collisionless plume length downstream of the magnetic nozzle exit ($z = 460\text{ mm}$) for four primary validation instruments:

1. **RF-compensated Langmuir probe:** Swept radially and axially across the exit plane ($z = 460\text{ to }700\text{ mm}$) to map plasma density $n_e$, electron temperature $T_e$ (target 8 to 12 eV), and ambipolar plasma potential drop across the magnetic beach.
2. **Three-axis B-dot magnetic induction probe:** Measures diamagnetic plasma currents and downstream induced magnetic field perturbation $\Delta \vec{B}$ to verify super-Alfvenic magnetic nozzle detachment.
3. **Inverted-pendulum null-displacement thrust stand:** Measures net axial thrust across 1 to 5 kW RF power sweeps (36.0 mN nominal at 3.0 kW) with sub-millinewton calibration via electrostatic combs or known weights.
4. **Optical emission spectroscopy (OES):** Monitors Ar I (811.5 nm) and Ar II (488.0 nm) line ratios to confirm blue-core Helicon mode jump and verify zero copper or quartz impurity lines from wall erosion.

### 5.4 Bill of Materials, CAD Files, and Laboratory Safety Interlocks

- **Complete 13-item university BOM (estimated total 21,450 USD):** [BOM_SOLOMON_LAB_3KW.csv](../testbed/BOM_SOLOMON_LAB_3KW.csv)
- **Laboratory Standard Operating Procedure (SOP):** [SOP_SOLOMON_LAB_3KW.md](../testbed/SOP_SOLOMON_LAB_3KW.md)
- **Parametric 3D CAD workspace and STEP/STL exports:** [cad/testbed/README.md](../../cad/testbed/README.md) (`solomon_lab_3kw_full.step`, `solomon_lab_3kw_cutaway.step`, and watertight STL meshes)
- **Executable physics, RF SPICE, and diagnostics solvers:** [sim/testbed/solver_lab_3kw.py](../../sim/testbed/solver_lab_3kw.py), [sim/testbed/lab_electronics_spice.py](../../sim/testbed/lab_electronics_spice.py), [sim/testbed/lab_13p56mhz_class_de.cir](../../sim/testbed/lab_13p56mhz_class_de.cir), and [sim/testbed/diagnostics/lab_diagnostics_pipeline.py](../../sim/testbed/diagnostics/lab_diagnostics_pipeline.py)

Mandatory benchtop safety interlocks before energizing RF or magnet supplies:

1. Enclose the 13.56 MHz Nagoya-III antenna, vacuum variable capacitor L-match box, and coax feedthrough inside a grounded aluminum RF Faraday enclosure interlocked with door limit switches.
2. Interlock all three DC coil supplies and the 3 kW RF generator to a chilled-water flow switch ($\ge 4.5\text{ L/min}$) and coil bobbin K-type thermocouples (trip at 110 C).
3. Interlock RF enable to vacuum chamber Pirani/cold-cathode pressure gauges ($p < 0.2\text{ Pa}$) and directional coupler reflected-power trip ($P_{\text{ref}} > 300\text{ W}$).
4. Provide an oxygen-depletion monitor in the laboratory bay whenever operating compressed argon cylinders inside enclosed test cells.
