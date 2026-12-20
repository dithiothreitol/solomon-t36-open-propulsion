# Companion Preliminary Design Review (PDR): SOLOMON-P54 Power Module (53.6 MWth / 15.0 MWe)

Platform: SOLOMON-15 nuclear-electric Mars transfer vehicle (15.0 MWe net electrical bus feeding four active SOLOMON-T36 thrusters at 14.50 MWe plus 0.50 MWe ship auxiliary loads).
Verification script: `sim/python/solomon_sim/p54_reactor_brayton.py`.
Polish PDR document: [PDR_SOLOMON_P54_PL.md](../pl/PDR_SOLOMON_P54_PL.md).
Main thruster PDR: [PDR_SOLOMON_T36_EN.md](PDR_SOLOMON_T36_EN.md).

## 1. Scope and Open-Science Boundary

This companion PDR establishes a thermodynamically closed conceptual baseline for the SOLOMON-P54 nuclear power generation module integrated with the SOLOMON-T36 propulsion cluster. All calculations rely exclusively on open thermodynamic equations, publicly available NASA space-reactor literature (SP-100, Prometheus/JIMO, and DRA 5.0), and commercial ceramic-matrix composite (CMC) and refractory alloy temperature limits. No restricted nuclear fuel fabrication, enrichment, or export-controlled reactor internals are specified.

## 2. Closed Recuperated He-Xe Brayton Thermodynamics

SOLOMON-P54 uses a 53.6 MWth gas-cooled fast fission reactor coupled to four parallel closed recuperated Brayton loops (3.75 MWe net electrical output per loop). The working fluid is a monatomic helium-xenon mixture with molar mass $M = 40\text{ g/mol}$ ($\gamma = 5/3$, $c_p = 519.65\text{ J/(kg}\cdot\text{K)}$), balancing high convective heat transfer against low turbomachinery stage count.

Thermodynamic verification in `p54_reactor_brayton.py` confirmed a strict Carnot coupling between turbine inlet temperature $T_3$, net electrical efficiency $\eta_{\text{net}} \ge 28\%$, and effective radiative rejection temperature $T_{\text{rad,eff}} = 850\text{ K}$. Because compressor work absorbs roughly two-thirds of turbine work in a closed gas cycle, meeting both $\eta_{\text{net}} = 28\%$ and an 850 K radiator simultaneously requires $T_3 / T_1 \ge 2.30$ and a low pressure ratio near $PR = 1.70$ with a high-effectiveness recuperator ($\varepsilon_{\text{rec}} = 0.95$).

| Parameter | P54-A (Locked Baseline Match) | P54-B (Conservative 1450 K Sensitivity) |
| :--- | :---: | :---: |
| Turbine technology | Film-cooled SiC/SiC CMC or W-Re | Uncooled Mo-TZM or ODS superalloy |
| Core thermal power $P_{\text{th}}$ | 53.6 MWth | 53.6 MWth |
| Compressor inlet $T_1$ | 765 K | 580 K |
| Compressor outlet $T_2$ | 968 K ($PR = 1.70$, $\eta_c = 89\%$) | 755 K ($PR = 1.80$, $\eta_c = 88\%$) |
| Reactor inlet $T_6$ (recuperator cold exit) | 1474 K ($\varepsilon_{\text{rec}} = 95\%$) | 1163 K ($\varepsilon_{\text{rec}} = 94\%$) |
| Turbine inlet $T_3$ | 1800 K | 1450 K |
| Turbine outlet $T_4$ | 1501 K ($\Delta P/P = 3.5\%$, $\eta_t = 92.5\%$) | 1189 K ($\Delta P/P = 4.0\%$, $\eta_t = 91.5\%$) |
| Gas cooler inlet $T_5$ (recuperator hot exit) | 995 K | 781 K |
| He-Xe flow rate per unit (4 active loops) | 79.2 kg/s | 89.9 kg/s |
| Net electrical power $P_e$ ($\eta_{\text{net}}$) | 15.14 MWe (28.2%) | 15.35 MWe (28.6%) |
| Heat rejected to main radiator $Q_{\text{rej}}$ | 38.46 MWth | 38.25 MWth |
| Effective radiative sink $T_{\text{rad,eff}}$ | 852 K | 653 K |
| Required main radiator area ($\varepsilon = 0.88$, $\eta_f = 0.85$) | 859 m2 (budget 872 m2) | 2479 m2 (+1607 m2 penalty) |

### Key Pre-CDR Thermodynamic Finding

Variant P54-A closes inside the locked SOLOMON-15 radiator area (859 m2 versus 872 m2 allocated in Stage 5) and delivers 15.14 MWe net electrical power. Achieving $T_3 = 1800\text{ K}$ relies on refractory UN/W-Re core fuel pins and compressor-bleed film-cooled SiC/SiC CMC turbine stages. If CDR material qualification caps reactor outlet temperature at 1450 K (P54-B), maintaining 28% closed-Brayton efficiency lowers $T_{\text{rad,eff}}$ to 653 K and expands the main radiator to 2479 m2 (+17 t radiator mass). An isothermal-condensation potassium Rankine cycle ($T_{\text{boiler}} = 1480\text{ K}$, $T_{\text{cond}} = 870\text{ K}$) remains the primary lower-temperature backup trade for CDR if uncooled 1450 K refractory alloys are mandated.

## 3. Conceptual Core Fuel Budget and Shadow Shielding

- **Fissile burnup margin:** At 53.6 MWth continuous power, thermal energy production over five full-power years (five autonomous 364-day Mars round trips) is 97,887 MWd. Assuming 0.95 MWd per gram of U-235 fissioned, total U-235 consumption is 103.0 kg. For a conceptual core loading of 3.40 t heavy metal using 19.75% enriched HALEU uranium nitride (671.5 kg initial U-235), five full-power years correspond to 3.03% heavy-metal burnup, remaining well below the 8% fast-reactor fuel pin burnup limit.
- **Conical W/LiH shadow shield:** Positioned immediately forward of the reactor pressure vessel, a layered conical shield consisting of 22 cm tungsten (gamma attenuation) and 75 cm lithium hydride (fast-neutron moderation and capture) shadows the six-crew habitat across the 70 m carbon-composite truss boom. Geometric inverse-square attenuation ($1/70^2$) combined with exponential neutron shielding ($1.9 \times 10^{-5}$ transmission including a 1.5x truss scatter factor) limits reactor dose at the habitat to 20.3 mSv/yr, well below the 50 mSv/yr occupational limit and small compared to interplanetary galactic cosmic radiation.

## 4. Mass Allocation and Integration with SOLOMON-15

All SOLOMON-P54 dry mass allocations maintain exact numerical parity with the Stage 5 ship closure (`sim/stage5_integration_crossaudit.ps1` and `sim/python/solomon_sim/stage5_mission.py`).

| Subsystem | Mass [t] | Notes |
| :--- | :---: | :--- |
| HALEU fast reactor core, vessel, and control drums | 12.0 | 53.6 MWth core, 3.40 t heavy metal, gas-cooled vessel |
| Conical W/LiH shadow shield | 10.1 | Sized for 20.3 mSv/yr habitat dose at 70 m separation |
| Four He-Xe Brayton turbogenerators and recuperators | 13.0 | 4x 3.75 MWe units, 79.2 kg/s He-Xe per loop |
| 10 kV DC PMAD, rectifiers, and switchgear | 7.0 | Fault-isolated high-voltage bus feeding 5 thruster PPUs |
| **SOLOMON-P54 Power Module Subtotal** | **42.1** | Excludes ship 3-loop radiators (20.4 t) and 70 m truss (6.0 t) |
