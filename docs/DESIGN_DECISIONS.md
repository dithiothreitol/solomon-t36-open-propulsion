# Engineering Design Decision Record (ADR)

This document records the major architectural trade-offs, rejected alternatives, and audit corrections made during the v0.1 Preliminary Design Review of SOLOMON-T36.

## ADR-01: Nuclear-Electric Fission Core Selected Over Fusion
- **Context:** The project targets the closest buildable-today (2026) precursor to a continuous-thrust magnetic-nozzle interplanetary drive.
- **Rejected alternatives:**
  - Compact continuous fusion torch (book-level 1 g at 350,000 s requires 8.75 TW jet power for a 500 t ship and roughly 169,000 m2 of 1500 K radiators even at 99% efficiency, plus unproven terrestrial $Q_{\text{eng}} > 1$).
  - Pulsed nuclear detonation propulsion (Project Orion) and Nuclear Salt-Water Rockets (blocked by the 1963 Partial Test Ban Treaty, radiological fallout, and extreme criticality risks).
- **Decision:** Use a 53.6 MWth HALEU fast fission reactor with four closed He-Xe Brayton units (15.0 MWe net, 28% efficiency) driving five 3.625 MWe electrodeless RF magnetoplasma thrusters.

## ADR-02: Electrodeless RF Architecture Selected Over Applied-Field MPDT
- **Context:** A single Mars round trip requires roughly 6500 to 7000 operating hours per thruster, and multi-mission reuse requires over 25,000 hours.
- **Decision:** Use an electrodeless Helicon plus two-phase rotating ICRH plasma source with an HTS REBCO magnetic nozzle to eliminate high-current hollow-cathode erosion.

## ADR-03: Upstream Magnetic Choke Placement
- **Context:** Placing a high-field choke downstream of an ICRH heating section reflects heated ions upstream due to magnetic moment conservation ($\mu = E_\perp / B$).
- **Decision:** Place the 3.63 T magnetic choke C2 at $z = 0.95\text{ m}$ upstream of the 1.83 T ICRH beach C3 at $z = 1.50\text{ m}$ (mirror ratio 1.98), with monotonically decreasing axial induction toward the nozzle exit.

## ADR-04: 600 A Two-in-Hand REBCO Winding and 2.5 Ohm Center-Tap Quench Dump
- **Context:** The initial 300 A winding had $L_{C2} = 7.59\text{ H}$ and failed adiabatic copper quench limits. A subsequent coupled 4x4 inductance audit revealed total series inductance $L_{\text{tot}} = 3.08\text{ H}$ across C1 to C4, leaving only a 2% margin at $R_{\text{dump}} = 1.5\text{ }\Omega$.
- **Decision:** Wind all four series coils at 600 A using two-in-hand 12 mm REBCO tape co-wound with 200 um OFHC copper ($A_{\text{Cu}} = 3.36\text{ mm}^2$) and discharge into a center-tap grounded 2.5 Ohm dump resistor ($\pm 750\text{ V}$ to ground, $\tau = 1.23\text{ s}$, hotspot below 165 K, 1.65x margin below 200 K).

## ADR-05: Three-Loop Ship Thermal Architecture for SiC Electronics
- **Context:** SiC MOSFETs (175 C maximum junction temperature) cannot reject heat to a 550 K radiator.
- **Decision:** Split ship thermal rejection into three loops: 850 K Brayton (872 m2, 38.6 MWth), 580 K thruster ceramics and antennas (208 m2, 2.0 MWth), and 375 K SiC power electronics and cryostat warm bore (835 m2, 1.4 MWth). Total radiator area is 1915 m2 (20.4 t).

## ADR-06: Active 2.5 MPa Helium Micro-Channel Cooling Selected for AlN Liner
- **Context:** NaK-78 liquid metal has a 0.42 mm skin depth at 0.704 MHz and shields RF fields. Pure radiation cooling to a 580 K shroud drives AlN to 1631 K (above its 1550 K long-duration vacuum sublimation limit) and pBN to 1942 K.
- **Decision:** Restrict NaK-78 exclusively to the upstream W-25Re back-plate outside the RF zone. Cool the 5 mm sintered AlN liner (215 kW audited load, 260 kW design load) and hollow Cu-Cr-Zr RF antennas with RF-transparent pressurized helium at 2.5 MPa (25 bar), holding $T_{\text{AlN,max}} = 712\text{ K}$ with a thermoelastic safety factor of 29 and 12 kWe blower power.

## ADR-07: Liquid Argon Mars Baseline and 1-Sol HEMO Parking Orbit
- **Context:** Low Mars Orbit (400 km circular) requires 40.7 t of argon for low-thrust spiral capture and escape, breaking the autonomous round-trip mass budget.
- **Decision:** Lock the baseline to liquid argon (278 t, 199 m3) and the NASA DRA 5.0 1-Sol HEMO Mars parking orbit (500 km by 33,800 km, 4.0 t argon required within an 8.0 t ops budget), achieving a 364-day autonomous crewed round trip with 11.5 t unused argon reserve.
