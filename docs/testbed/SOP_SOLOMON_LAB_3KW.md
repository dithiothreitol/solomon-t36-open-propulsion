# Standard Operating Procedure: SOLOMON-T36-LAB 3 kW University Testbed

**Document ID:** `SOL-SOP-LAB-001`  
**Applicable Hardware:** `SOLOMON-T36-LAB` (1 to 5 kW Helicon and Magnetic-Nozzle Demonstrator on ISO-K 250 Flange)  
**Documentation License:** Creative Commons Attribution-ShareAlike 4.0 International (`CC-BY-SA-4.0`)

---

## 1. Pre-Vacuum Inspection and Mechanical Setup

1. Inspect the 60 mm ID by 66 mm OD fused quartz discharge tube (or sintered AlN upgrade tube) for cracks, thermal discoloration, or Viton O-ring seal nicks prior to mounting on the ISO-K 250 / DN250 chamber port.
2. Verify concentric alignment of the 120 mm Nagoya-III Ag-plated OFHC copper saddle antenna (70 mm ID, 78 mm OD) and G10-FR4 coil bobbin sleeve (82 mm ID, 88 mm OD) against the master clearances in [cad/testbed/README.md](../../cad/testbed/README.md).
3. Torque the ISO-K 250 claw clamps evenly around the chamber flange and leak-check the Swagelok 1/4 in argon feed line with helium mass spectrometry or rate-of-rise testing to confirm leak rate below $1.0 \times 10^{-7}\text{ Pa}\cdot\text{m}^3/\text{s}$.
4. Close and latch the grounded aluminum RF Faraday enclosure surrounding the 13.56 MHz Nagoya-III feedthrough, 470 pF fixed shunt padding capacitor, and dual 15 to 500 pF vacuum variable capacitor L-match box (`sim/testbed/lab_13p56mhz_class_de.cir`).

## 2. Mandatory Safety Interlock Verification

Verify all five hardware interlocks before energizing DC magnet supplies or the 13.56 MHz SiC Class-DE RF generator:

1. **Chilled Water Loop:** Start the 5 kW recirculating lab chiller at 20 C and confirm flow switch closure at $\ge 4.5\text{ L/min}$ (nominal 6.0 L/min yields 9.8 K bulk temperature rise at 4.11 kW total coil dissipation).
2. **Coil Thermal Trips:** Confirm K-type thermocouples mounted on `L1_Helicon`, `L2_Choke`, and `L3_Beach` copper chill plates read ambient temperature and trip DC supplies above 110 C.
3. **Vacuum Gate:** Evacuate the university test chamber via the 4000 L/s turbo/cryo stack to base pressure below $1.0 \times 10^{-3}\text{ Pa}$ ($7.5 \times 10^{-6}\text{ Torr}$). Verify RF enable interlock opens above 0.2 Pa.
4. **RF Reflected-Power Trip:** Verify directional coupler forward/reflected calibration and confirm automated RF blanking triggers if reflected power exceeds 300 W (VSWR > 2.0 at 3.0 kW).
5. **Bay Atmosphere Monitor:** Confirm laboratory oxygen-depletion monitor is active whenever compressed argon cylinders are open in enclosed test bays.

## 3. Nominal 3.0 kW Ignition and L-Match Tuning Sequence

1. **Argon Gas Stabilization:** Command the 0 to 200 sccm thermal mass flow controller to 85 sccm (2.53 mg/s argon). Confirm chamber background pressure stabilizes near 0.0359 Pa ($2.69 \times 10^{-4}\text{ Torr}$, Ar+ CEX mean free path 0.29 m).
2. **Magnetic Field Ramp:** Ramp the three programmable DC coil supplies smoothly at 5 A/s to the locked mirror-ratio 1.95 operating point:
   - `L1_Helicon`: 16 A (2.2 V, 0.04 kW) -> 42.8 mT
   - `L2_Choke`: 80 A (38.1 V, 3.05 kW) -> 221.5 mT
   - `L3_Beach`: 60 A (17.2 V, 1.03 kW) -> 113.5 mT
3. **Pre-Set L-Match Capacitors:** Set the stepper-driven vacuum variable capacitors to the nominal 3.0 kW match coordinates computed by `sim/testbed/lab_electronics_spice.py` ($C_{\text{shunt,var}} = 266\text{ pF}$ in parallel with the 470 pF fixed pad; $C_{\text{series,var}} = 444\text{ pF}$).
4. **RF Ignition and Helicon Mode Jump:** Enable the 13.56 MHz SiC Class-DE driver at 300 W forward power to ignite capacitive plasma. Increase forward power smoothly to 1.0 kW while trimming $C_{\text{shunt,var}}$ and $C_{\text{series,var}}$ to hold VSWR below 1.10 until the blue-core Helicon mode jump appears on OES (sharp rise in Ar II 488.0 nm line intensity).
5. **Nominal 3.0 kW Steady Point:** Ramp forward RF power to 3.0 kW, verify VSWR < 1.05, confirm quartz tube outer wall temperature remains below 380 K, and hold thermal equilibrium for 60 seconds prior to diagnostic scans.

## 4. Plume Diagnostic Acquisition and Data Reduction

Record synchronized time-series streams and reduce experimental data using `sim/testbed/diagnostics/lab_diagnostics_pipeline.py`:

1. **Inverted-Pendulum Thrust Stand:** Acquire 20 seconds of pre-fire zero-thrust baseline, 20 seconds of steady firing at 1.0, 3.0, and 5.0 kW, and 20 seconds of post-fire baseline for linear thermal drift subtraction (expected nominal thrust 36.0 mN, $I_{sp} = 1452\text{ s}$ at 3.0 kW and 85 sccm Ar).
2. **RF-Compensated Langmuir Probe:** Execute radial and axial bias sweeps (-25 V to +62 V) across $z = 460\text{ to }700\text{ mm}$ and run `fit_langmuir_iv()` to extract $T_e$, $n_e$, $V_p$, and $V_f$.
3. **Three-Axis B-Dot Probe:** Acquire 20 ms pulsed shots across $z = 460, 520, 580, 640, 700\text{ mm}$ and run `reduce_bdot_detachment()` to reconstruct diamagnetic $\Delta B_z(z)$ and local plasma $\beta(z)$.

## 5. Normal Shutdown and Emergency Abort

- **Normal Shutdown:** Ramp RF power to 0 W over 5 seconds, ramp coils `L1` through `L3` to 0 A at 10 A/s, close the argon MFC after 30 seconds, and keep chilled water running for 5 minutes until all coil thermocouples drop below 30 C.
- **Emergency Abort:** Triggering the red emergency stop opens the 400 V DC RF bus contactor and all three magnet supply enables immediately while preserving chilled water flow and vacuum chamber pumping.
