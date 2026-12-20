# SOLOMON-II (v2.0): Future Fusion Power Core Integration Study

**Document ID:** `SOL-STUDY-V2-EN`  
**Polish Version:** [STUDY_SOLOMON_II_V2_PL.md](../pl/STUDY_SOLOMON_II_V2_PL.md)  
**Baseline Reference:** Locked 2026 `SOLOMON-15` / `SOLOMON-P54` (15.0 MWe HALEU fission) and `SOLOMON-T36` CDR v1.0 ([CDR_PACKAGE_V1_EN.md](CDR_PACKAGE_V1_EN.md))  
**Executable Solver:** [sim/future_v2/solver_solomon_ii_fusion.py](../../sim/future_v2/solver_solomon_ii_fusion.py)  
**Maturity Status:** Conditional Architectural Study (TRL 2 to 3; dependent on terrestrial $Q_{\text{eng}} > 1$ demonstration)

---

## 1. Scope and Engineering Baseline Boundary

This study defines the quantitative engineering entry gates and spacecraft integration pathway for upgrading the 15.0 MWe `SOLOMON-P54` fast-fission power core with a compact pulsed Field-Reversed Configuration (FRC) or Direct Fusion Drive (DFD) power source, while retaining the CDR v1.0 `SOLOMON-T36` 40 K HTS REBCO magnetic nozzle, 2.5 MPa helium-cooled AlN ceramic liner, 10 kV DC modular power bus (`IF-01`), and liquid-argon Mars-only mission architecture.

Consistent with the physics boundaries of this repository, this document does not assume that engineering net-gain fusion ($Q_{\text{eng}} > 1$) is available in 2026. The locked flight baseline remains the 15.0 MWe HALEU fast-fission vehicle `SOLOMON-15` ($\alpha = 6.34\text{ kg/kWe}$, 162.4 t dry mass, 278 t liquid argon, 440.4 t HEEO departure mass, 364-day Mars round trip to 1-Sol HEMO). Instead, `SOLOMON-II` establishes the exact numerical performance thresholds that a future terrestrial fusion reactor must experimentally surpass before it delivers a verified system advantage over `SOLOMON-P54`.

![SOLOMON-II v2.0 Conditional Fusion Power Core Trade Study](../assets/solomon_ii_v2_trade_study.png)

---

## 2. First-Law Engineering Net-Gain Gate ($Q_{\text{eng}}$ vs $Q_{\text{sci}}$)

In space propulsion, scientific plasma gain ($Q_{\text{sci}} = P_{\text{fus}} / P_{\text{in,plasma}}$) is insufficient to size a spacecraft power core. Because space power plants operate in a closed thermal loop, every watt of recirculating driver power ($P_{\text{driver}} = P_{\text{gross}} / Q_{\text{eng}}$) increases radiator area and mass. By first-law energy conservation around the closed plant boundary, rejected waste heat per unit net electrical output scales as:

$$\frac{P_{\text{waste}}}{P_{\text{net}}} = \frac{P_{\text{fus,eff}} - P_{\text{net}}}{P_{\text{net}}} = \frac{1}{\eta_{\text{net}}} - 1$$

Accounting for realistic energy partitioning (including Bremsstrahlung and synchrotron radiation that heats the first wall at thermal Brayton efficiency $\eta_{\text{th}}$ rather than inductive direct energy conversion efficiency $\eta_{\text{DEC}}$), `solver_solomon_ii_fusion.py` evaluates three compact fusion candidates:

| Fusion Candidate | Fuel Cycle | Direct / Thermal Split | $\eta_{\text{DEC}}$ / $\eta_{\text{th}}$ / $\eta_{\text{drv}}$ | $Q_{\text{sci}}$ at $Q_{\text{eng}} = 1$ | $Q_{\text{sci}}$ at $Q_{\text{eng}} = 3$ | Study Point ($Q_{\text{sci}} \to Q_{\text{eng}}$) | Net Eff. $\eta_{\text{net}}$ | Waste Heat [MWth/MWe] | 850 K Rad [m2/MWe] |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Pulsed FRC (Inductive DEC) | D-3He (5% D-D n) | 75% / 25% | 0.70 / 0.32 / 0.80 | 0.91 | 5.04 | 8.0 -> 4.43 | 53.6% | 0.86 | 19.5 |
| Direct Fusion Drive (SOL+DEC) | D-3He (5% D-D n) | 70% / 30% | 0.65 / 0.30 / 0.75 | 1.25 | 6.15 | 9.5 -> 4.37 | 47.3% | 1.11 | 25.2 |
| Pulsed FRC (Thermal Blanket) | D-T (80% 14.1 MeV n) | 18% / 82% | 0.65 / 0.35 / 0.80 | 1.37 | 7.07 | 12.0 -> 4.73 | 35.4% | 1.83 | 41.3 |
| **Locked 2026 Fission (`SOLOMON-P54`)** | **HALEU Fast Fission** | **0% / 100%** | **N/A / 0.28 / N/A** | **N/A** | **N/A** | **Demonstrated** | **28.0%** | **2.57** | **58.1** |

Key findings from the engineering gain analysis:

1. **Radiator parity threshold:** A pulsed D-3He FRC with 70% inductive direct energy conversion matches the specific waste-heat rejection of `SOLOMON-P54` (2.57 MWth/MWe at 28% net Brayton efficiency) once $Q_{\text{eng}} \ge 1.38$.
2. **Practical propulsion gate:** Operating between $Q_{\text{eng}} = 1.0$ and $Q_{\text{eng}} = 2.5$ imposes steep recirculating driver mass and waste-heat penalties. Achieving a decisive reduction in 850 K primary radiator area (from 58.1 m2/MWe down to 19.5 m2/MWe) requires $Q_{\text{eng}} \ge 3.0$ ($Q_{\text{sci}} \ge 5.04$ for D-3He pulsed FRC).
3. **Thermal D-T penalty:** Because 80% of D-T fusion energy leaves as 14.1 MeV neutrons that must pass through a thermal cycle ($\eta_{\text{th}} \approx 35\%$), a D-T core requires more than double the radiator area per MWe (41.3 m2/MWe) compared to a charged-particle-dominated D-3He FRC (19.5 m2/MWe).

---

## 3. 40 K HTS REBCO Neutron Shielding Trade

Retaining the `SOLOMON-T36` 40 K HTS REBCO superconducting coils imposes two strict nuclear limits over a 2.0 full-power-year (FPY, approximately three Mars round trips) service life:

1. **Fast neutron fluence limit ($E > 0.1\text{ MeV}$):** Must remain below $3.0 \times 10^{22}\text{ n/m}^2$ to prevent critical-current ($J_c$) degradation in 2G REBCO tape.
2. **40 K cryogenic nuclear heat load:** Must remain below 10.0 W per 333.4 kg thruster coil pack to stay within the pulse-tube cryocooler capacity margin established in CDR v1.0 (`IF-07`).

Using first-principles volumetric kerma heating ($q_{\text{nuc}} = \Phi E_n \Sigma_a / \rho$ with $\Sigma_a / \rho = 4.0 / 8900\text{ m}^2/\text{kg}$ in REBCO/Cu) and a tungsten / boron-carbide / lithium-hydride composite shield ($\rho = 6800\text{ kg/m}^3$), `solver_solomon_ii_fusion.py` compares four shielding geometries:

| Configuration | Neutron Fraction & Energy | Fusion Power [MW] | Shield Geometry | W/B4C/LiH Thickness [cm] | Shield Mass [t] | 2-FPY Fluence [n/m2] | 40 K Nuclear Heat [W] | Status |
| :--- | :---: | :---: | :--- | :---: | :---: | :---: | :---: | :---: |
| D-3He FRC 15 MWe -> Aft T36 Shadow | 5%, 2.45 MeV | 31.5 | Shadow disc (5.0 m boom) | 39 | 16.3 | $8.20 \times 10^{21}$ | 7.64 | PASS |
| D-3He FRC 30 MWe -> Aft T36 Shadow | 5%, 2.45 MeV | 63.0 | Shadow disc (5.0 m boom) | 45 | 18.8 | $8.09 \times 10^{21}$ | 7.54 | PASS |
| D-3He DFD 30 MWe -> In-Bore HTS | 5%, 2.45 MeV | 72.0 | 4-pi cylinder (1.25 m) | 70 | 65.8 | $7.82 \times 10^{21}$ | 7.28 | PASS |
| D-T FRC 30 MWe -> In-Bore HTS | 80%, 14.1 MeV | 86.0 | 4-pi cylinder (1.25 m) | 139 | 175.7 | $1.45 \times 10^{21}$ | 7.78 | PASS |

This result establishes a decisive architectural conclusion: wrapping 40 K HTS coils directly around a 30 MWe D-T fusion chamber requires 175.7 t of 4-pi shielding (heavier than the entire dry mass of `SOLOMON-15`), and even an in-bore D-3He DFD requires 65.8 t of shielding. By contrast, placing a warm-coil pulsed D-3He FRC power core 5.0 m upstream of the aft `SOLOMON-T36` thruster cluster behind a 1.40 m radius W/B4C/LiH shadow disc holds 40 K nuclear heating below 7.7 W at only 16.3 t (15 MWe) to 18.8 t (30 MWe) of shield mass, saving 47 t to 157 t.

---

## 4. Modular `IF-01` Drop-In Integration and Mars Mission Closure (`DOP853`)

Because `SOLOMON-T36` receives all primary power through the locked `IF-01` 10 kV DC ship bus (3.625 MWe per active unit), replacing `SOLOMON-P54` with a conditional D-3He pulsed FRC core requires zero modifications to the qualified `SOLOMON-T36` plasma chamber, 40 K REBCO coils, 2.5 MPa helium AlN liner, or SiC PPU modules.

All three mission tiers below hold the 6-crew habitat, payload, and base tankage fixed at the Stage 5 value (67.3 t), apply the same 20% ship-level margin on all power and propulsion hardware (including the full computed W/B4C/LiH shadow shield mass and 10.65 kg/m2 radiators), retain the 1-Sol HEMO Mars parking orbit (8.0 t argon operations budget, 40-day stay), use liquid argon exclusively, and close via 8th-order adaptive `DOP853` integration:

| Mission Tier | Net Electric Power | `SOLOMON-T36` Cluster | System $\alpha$ [kg/kWe] | Dry Mass [t] | Liquid Argon [t] | HEEO Mass [t] | Cruise $I_{sp}$ (Out / Ret) | Mars Round Trip (Out + Stay + Ret) | Argon Reserve [t] | Total Radiators [m2] |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **SOLOMON-15 (2026 Locked)** | **15.0 MWe** | **4 active + 1 spare** | **6.34** | **162.4** | **278** | **440.4** | **4500 / 5000 s** | **176 + 40 + 148 = 364 d** | **+11.5** | **1915** |
| SOLOMON-II Tier 2A (Drop-In) | 15.0 MWe | 4 active + 1 spare | 4.91 | 140.3 | 262 | 402.3 | 4500 / 5000 s | 164 + 40 + 138 = 342 d | +13.1 | 1336 |
| SOLOMON-II Tier 2B (Modular 2x) | 30.0 MWe | 8 active + 2 spare | 4.12 | 194.8 | 378 | 572.8 | 5000 / 5000 s | 132 + 40 + 116 = 288 d | +15.2 | 2672 |

Performance gains relative to the locked 2026 HALEU fission baseline:

- **Tier 2A (15 MWe drop-in core swap):** Reduces total ship radiator area by 30.2% (1915 m2 to 1336 m2), cuts dry mass by 22.1 t, lowers HEEO departure mass by 38.1 t (from 440.4 t to 402.3 t), and shortens the Mars round trip by 22 days (364 d to 342 d) with zero thruster re-qualification.
- **Tier 2B (30 MWe modular expansion with 8+2 `SOLOMON-T36` units):** Operating both legs at the locked 5000 s CDR operating point (812.0 N cluster thrust) shortens the Mars round trip by 76 days (from 364 days down to 288 days, or 9.5 months including a 40-day Mars HEMO stay) with +15.2 t unused argon reserve.

---

## 5. Mandatory Terrestrial Entry Gates Before `SOLOMON-II` PDR

No flight engineering commitment to `SOLOMON-II` is justified until terrestrial fusion experiments satisfy all six quantitative entry gates below:

| Gate ID | Required Terrestrial Demonstration | Quantitative Threshold | Current Status (2026) |
| :--- | :--- | :--- | :--- |
| `G1` | Sustained engineering net electrical gain | $Q_{\text{eng}} \ge 3.0$ ($Q_{\text{sci}} \ge 5.04$ for D-3He FRC) over multi-minute bursts | Not met (TRL 2 to 3) |
| `G2` | High-efficiency inductive direct energy conversion | $\eta_{\text{DEC}} \ge 65\%$ delivering regulated 10 kV DC into resistive/capacitive bus | Not met (TRL 3) |
| `G3` | Compact core and power-conditioning specific mass | Total core + DEC + shadow shield + radiator $\alpha_{\text{sys}} < 4.5\text{ kg/kWe}$ (with 20% margin) | Not met (TRL 2) |
| `G4` | High-repetition pulsed chamber durability | $> 10^8$ pulses ($> 1000\text{ h}$ continuous operation) without first-wall or switch failure | Not met (TRL 3) |
| `G5` | Industrial Helium-3 fuel supply or D-D catalyzed breeding | Multi-kilogram 3He procurement or closed-cycle D-D catalyzed 3He production | Not met (TRL 2) |
| `G6` | 40 K HTS REBCO shadow-shield verification | W/B4C/LiH shadow disc $\le 20\text{ t}$ maintaining $< 10\text{ W}$ nuclear heat at 40 K | Analytically closed |

Until Gates `G1` through `G5` are experimentally demonstrated on Earth, the locked 2026 `SOLOMON-P54` HALEU fission core and `SOLOMON-T36` CDR v1.0 thruster architecture remain the sole flight-viable engineering baseline of this repository.
