# SOLOMON-T36 Model Fidelity, Maturity Scope, and Experimental Validation Matrix

**Document ID:** `SOL-VV-130-EN`  
**Version:** 1.3.0 (Open Reference Design and Pre-CDR Analytical Baseline)  
**License:** `CC-BY-SA-4.0` (documentation and figures), `MIT` (verification code)

![SOLOMON-T36 v1.3 Literature V&V and Neutron Durability Dashboard](../assets/solomon_v13_vv_and_radiation.png)

## 1. Engineering Maturity Scope (Pre-CDR Open Reference Design)

In spaceflight systems engineering standards (NASA NPR 7120.5 and ECSS-E-ST-10), a formal flight Critical Design Review (CDR) requires frozen manufacturing drawings with full Geometric Dimensioning and Tolerancing (GD&T), material qualification coupons, and successful test results from an Engineering Model (EM) hardware unit.

The `SOLOMON-T36` repository represents an **Analytical Open Reference Design and Pre-CDR Baseline** (Phase A / early Phase B maturity). No vacuum-chamber hardware test data have been acquired yet for `SOLOMON-T36` or `SOLOMON-T36-LAB`. The companion package [CDR_PACKAGE_V1_EN.md](CDR_PACKAGE_V1_EN.md) establishes the complete interface control structure (`IF-01` through `IF-07`), failure-mode framework (FMEA), qualification test gates (`QT-01` through `QT-06`), and buildable 3 kW testbed architecture required to enter hardware prototyping. It must be interpreted as an open analytical baseline ready for experimental validation, rather than flight-qualified hardware.

## 2. Blind Verification and Validation (V&V) Against Published Experimental Literature

To anchor the analytical models against real vacuum-chamber hardware before benchtop testing begins, [benchmark_vx200_hdlt.py](../../sim/validation/benchmark_vx200_hdlt.py) evaluates the **unmodified** `SOLOMON-T36` Stage 1 conservation equations, 2D multiphysics solvers, and 3 kW benchtop solver directly against peer-reviewed experimental measurements from the Ad Astra Rocket Company `VX-200` 200 kW argon magnetoplasma thruster and published 1 to 6 kW argon helicon magnetic-nozzle thrusters. No internal constants are refitted for this benchmark.

| Benchmark Metric | Published Experimental Reference | Measured Value / Band | SOLOMON Prediction | Residual vs Center | Physical Interpretation of Residual |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `VX-200` RF-to-jet efficiency (`4900 s`, `200 kW` Ar) | Longmier et al., *J. Propul. Power* 27(4), 2011 | `72 +/- 9 %` (`63 to 81 %`) | `74.35 %` | `+3.3%` (`0.27 sigma`) | Lies cleanly inside 1-sigma measured uncertainty. |
| `VX-200` thrust (`4900 s`, `200 kW` Ar) | Longmier et al., *J. Propul. Power* 27(4), 2011 | `5.7 to 5.8 N` (`+/- 12.5%`) | `6.19 N` | `+7.6%` | Positive offset matches unmodeled neutral charge-exchange (CEX) drag. |
| `VX-200` high-thrust mode `T/P` (`1660 s` Ar) | Longmier et al., *J. Propul. Power* 27(4), 2011 | `51 mN/kW` | `56.05 mN/kW` | `+9.9%` | Low-Isp residual reflects unmodeled incomplete neutral utilization and CEX losses. |
| `VX-200` optimal power split `ICH:Helicon` (`1660 s`) | Longmier et al., *J. Propul. Power* 27(4), 2011 | `~0.70 : 1` | `0.65 : 1` | `-7.3%` | Bottom-up ionization and heating split reproduces measured throttle ratio. |
| `VX-200` magnetic nozzle divergence efficiency | Olsen et al., *IEEE TPS* 43(1), 2015; Longmier 2011 | `93 to 96 %` (`93%` baseline) | `95.33 %` (2D ROM), `92.0 %` (Stage 1) | `+0.9%` | 2D detachment matches measured band; locked Stage 1 retains conservative `92%`. |
| `VX-200` ICRH RF coupling efficiency | Longmier et al., *J. Propul. Power* 27(4), 2011 | `85 to 89 %` | `88.0 %` (Stage 1), `94.9 %` (2D Stix) | `+1.1%` (Stage 1), `+9.1%` (2D Stix) | Idealized 2D Stix omits 3D end-fringe and coaxial feed losses, justifying locked `88%`. |
| `1 to 6 kW` Ar helicon thruster scaling (`3 kW` lab) | Takahashi, *Rev. Mod. Plasma Phys.* 2019; *Sci. Rep.* 2021 | `6 to 20 %` (`10 to 25 mN/kW`) | `8.54 %` (`12.0 mN/kW`, `1451 s`) | Conservative lower-mid band | Benchtop performance avoids optimistic overclaims for university chamber testing. |

## 3. 25,000-Hour NEP Neutron Irradiation Audit (AlN, REBCO, and SiC PPU)

High-thermal-conductivity sintered ceramics such as AlN transport heat predominantly via phonons and experience steep thermal conductivity degradation at low fast-neutron displacement doses (`0.001 to 0.1 dpa`, Snead, Zinkle, and White, *J. Nucl. Mater.* 340, 2005, pp. 187 to 202; Yano and Akiyoshi, *J. Nucl. Mater.*). [solver_aln_neutron_degradation.py](../../sim/multiphysics/cht_he_aln/solver_aln_neutron_degradation.py) couples the `53.6 MWth` `SOLOMON-P54` fast-neutron leakage source (`1.07e18 n/s`, 25% core leakage) across `25,000 h` (`9.0e7 s`, `2.85 FPY`) into the Snead reciprocal thermal-resistance model at `700 K` (`k_0 = 120 W/(m*K)` down to a `-85%` saturation floor `k_sat = 18.0 W/(m*K)`).

| Spacecraft Shielding Regime (25,000 h) | Fast Fluence (`E > 0.1 MeV`) | AlN Damage `[dpa]` | `k_AlN` `[W/(m*K)]` | Liner `dT` `[K]` | Stress `sigma_th` `[MPa]` | Safety Factor | Inner `T_max` `[K]` | Subsystem Survival (`AlN / REBCO / SiC PPU`) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| BOL unirradiated locked baseline | `0.00` | `0.00` | `120.0` | `11.5` | `10.9` | `29.3x` | `712` | `PASS / PASS / PASS` |
| Main shadow-cone SiC PPU bay (`35 m`, atten `1e-5`) | `6.23e16 n/m^2` | `6.23e-9` | `120.0` | `11.5` | `10.9` | `29.3x` | `712` | `PASS / PASS / PASS` |
| Aft shadow-shielded thruster bay (`25 m`, atten `3e-4`) | `3.67e18 n/m^2` | `3.67e-7` | `119.9` | `11.5` | `10.9` | `29.3x` | `712` | `PASS / PASS / FAIL (SiC PPU)` |
| Unshielded close-coupled (`10 m`, atten `1.0`) | `7.64e22 n/m^2` | `7.64e-3` | `20.6` | `67.3` | `63.7` | `5.0x` | `768` | `PASS / FAIL / FAIL` |
| Worst-case high-dose saturation bound (`0.5 dpa`) | `5.00e24 n/m^2` | `0.50` | `18.0` | `76.9` | `72.9` | `4.4x` | `777` | `PASS / FAIL / FAIL` |

**Key NEP architectural conclusion:** Because the locked `2.5 MPa` helium cooling loop limits the AlN wall heat flux to `277 kW/m^2` across a `5 mm` wall, sintered AlN retains a `4.4x` flexural safety factor and `777 K` peak inner temperature (`773 K` below its `1550 K` vacuum sublimation limit) even under extreme `-85%` neutron saturation (`18.0 W/(m*K)`). The **governing radiation constraint** on the propulsion assembly is instead the **SiC MOSFET PPU** (`1.0e17 n/m^2 = 1.0e13 n/cm^2` fast-neutron displacement limit), which requires locating the PPU inverter bays inside the main reactor shadow cone (`d >= 35 m`, attenuation `<= 1.6e-5`, satisfied by the `1.0e-5` P54 W+LiH shield) with high-voltage DC bus routing aft to the thrusters.

## 4. Model Fidelity and Open Engineering Unknowns Matrix

This table distinguishes verified first-principles physics in the repository from reduced-order approximations and unverified hardware phenomena that require 3D solvers or vacuum-chamber testing.

| Subsystem / Phenomenon | Current Model Fidelity in Repo | Verification Status | Known Limitations and Open Unknowns | Planned Resolution Path |
| :--- | :--- | :--- | :--- | :--- |
| Magnetostatics `B(r, z)`, forces, mutual inductance | Exact 2D Biot-Savart and Neumann filament loops | Verified (exact math, `0.00 kN` Newton 3rd law) | Does not include ferromagnetic spacecraft structure perturbations | Negligible for Ti-6Al-4V / Al structure; check in 3D ElmerFEM |
| 40 K REBCO quench hotspot and dump voltage | 1D/2D coupled adiabatic + NIST copper/Kapton heat transfer | Verified (`100.7 K` 1D, `80.0 K` 2D, `+/-750 V`) | Quench detection latency assumed `100 ms`; excludes turn-to-turn AC screening currents | Run full 3D ElmerFEM deck (`elmer_quench_transient.sif`) and coil test |
| Helicon ionization and RF power balance | 0D/1D global energy-momentum conservation (`e_cost = 62 eV`) | V&V anchored to `VX-200` (`+3.3%` at `4900 s`, `+9.9%` at `1660 s`) | Omits radial neutral depletion, E-to-H-to-W mode jumps, and background chamber CEX | 2D/3D PIC-DSMC + `SOLOMON-T36-LAB` Langmuir sweeps |
| ICRH magnetic beach wave absorption | 2D `(r, z)` coupled Stix tensor `(E_r, E_theta)` with warm ion damping | Verified (`R_p = 3.41 Ohm`, `2.26%` Poynting err) | Idealized 2D omits 3D antenna end-straps, radial edge sheath, and nonlinear ponderomotive effects | Run 3D openEMS deck (`openems_icrh_faraday.py`) and VNA/plasma tests |
| Magnetic nozzle detachment | 2D axisymmetric two-fluid Alfven-Mach demagnetization | V&V anchored to `VX-200` (`95.3%` vs `93 to 96 %`) | Omits 3D drift-wave turbulence, anomalous cross-field electron transport, and ambipolar cooling | Hybrid PIC / 3D MHD + `SOLOMON-T36-LAB` 3-axis B-dot mapping |
| AlN liner CHT, sputtering, and neutron degradation | 2D CHT + Yamamura sputtering + Snead phonon resistance | Verified (`712 K` BOL, `777 K` EOL sat, `0.047 mm` erosion) | Excludes multi-cycle brazing creep fatigue (`AlN-to-Ti`) and transient 10 ms plasma-loss cyclic shock | Run 3D OpenFOAM CHT deck (`openfoam_case/`) + braze coupon testing |
| SiC PPU, LLC, and 13.56 MHz Class-DE RF driver | Event-aligned RK4 ZVS ODE + runnable SPICE netlists | Verified (`0.0 V` ZVS, `96.4%` lab, `94.2%` flight) | On the `10 kV` `SOLOMON-T36` LLC primary, 4-series `3.3 kV` SiC runs at `75.8%` `V_DS` (exceeding NASA/ESA `<= 50%` heavy-ion SEB derating, requiring 6 to 8 series switches or RHBD SiC in flight; resolved directly by the `600 V` / `1700 V` `35.3%` bus in `SOLOMON-T200-EM`). Also excludes PCB parasitics, `100 us` mode-jump protection, and ship EMC. | KiCad gate-driver PCB + 10 W NanoVNA benchtop test + full-power HIL |
| 3D Mars trajectory and mission closure | High-order `DOP853` heliocentric integration across 2033 to 2039 JPL ephemerides | Verified (`364 d` baseline, `384 d` P54-B 1450 K) | Uses continuous thrust arcs with simplified planetocentric HEEO/HEMO spiral `dV` budgets | Full N-body GMAT / Copernicus low-thrust spiral verification |
