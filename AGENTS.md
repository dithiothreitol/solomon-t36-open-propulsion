# Project Agent Instructions and Persistent Engineering Memory

This file provides persistent technical context and documentation rules for agents working in the `solomon-t36-open-propulsion` repository.

## 1. Locked Baseline Decisions

1. **Mission scope:** Mars-only baseline using liquid argon propellant (87 K, 1400 kg/m3). Do not add dual-propellant hydrogen ISRU or outer-planet (Ceres, Jupiter) mission modifications to the main baseline unless explicitly requested by the maintainer.
2. **Propulsion architecture:** Electrodeless RF variable-specific-impulse magnetoplasma thruster `SOLOMON-T36` (3.625 MWe per unit; 4 active units drawing 14.50 MWe plus 1 hot spare on the 15.0 MWe nuclear-electric `SOLOMON-15` transfer vehicle).
3. **Physics boundaries:** All components must remain within 2026 demonstrated physics and materials (HALEU fast fission, closed He-Xe Brayton at 28% net efficiency, 2G HTS REBCO tape at 40 K, SiC MOSFET power electronics, sintered AlN ceramics). Do not assume unproven engineering net-gain fusion ($Q_{\text{eng}} > 1$) or treaty-banned pulsed nuclear explosives.
4. **Ceramic liner cooling choice:** Active 2.5 MPa pressurized helium cooling in bonded AlN/Si3N4 micro-channels is locked as the baseline over both NaK-78 (rejected in RF zones due to 0.42 mm skin depth at 0.704 MHz) and pure radiation cooling (rejected because AlN reaches 1631 K above its 1550 K vacuum sublimation threshold and pBN reaches 1942 K).
5. **Magnetic topology and quench protection:** Four 600 A series-connected coils using two-in-hand 12 mm REBCO tape co-wound with 200 um OFHC copper ($L_{\text{tot}} = 3.08\text{ H}$, stored energy 0.55 MJ). The 3.63 T magnetic choke C2 must sit upstream of the 1.83 T ICRH beach C3 (mirror ratio 1.98). Quench protection uses a center-tap grounded 2.5 Ohm dump resistor ($\pm 750\text{ V}$ to ground, $\tau = 1.23\text{ s}$, hotspot below 165 K).
6. **Cryostat warm-bore RF shield:** The 380 K inner cryostat bore around the ICRH section requires 0.5 mm of silver-plated OFHC copper to hold RF eddy losses to 0.30 kW (compared to 2.77 kW on bare Ti-6Al-4V).
7. **Three-loop ship thermal rejection:** Maintain three separate radiator loops totaling 1915 m2 (20.4 t): 850 K Brayton (872 m2, 38.6 MWth), 580 K thruster ceramics and antennas (208 m2, 2.0 MWth), and 375 K SiC power electronics and cryostat bore (835 m2, 1.4 MWth).
8. **Mars parking orbit:** Keep the NASA DRA 5.0 1-Sol High Elliptical Mars Orbit (HEMO, 500 km by 33,800 km, 4.0 t argon round-trip within an 8.0 t ops allocation). Low Mars Orbit (400 km circular) is excluded because spiral capture and escape require 40.7 t argon.
9. **Closed Mars mission baseline:** 162.4 t ship dry mass (including 20% ship-level margin on power and propulsion, $\alpha = 6.34\text{ kg/kWe}$, and 10% thruster-level margin, 2159 kg/unit), 278 t liquid argon (199 m3), 440.4 t HEEO departure mass, 364-day round trip (176 d outbound at 4500 s, 40 d stay, 148 d return at 5000 s) with 11.5 t unused argon reserve.

## 2. Mandatory Verification Workflow

After modifying any design number, script, or specification:
1. Run `pwsh sim/run_all_gates.ps1` (or `powershell -ExecutionPolicy Bypass -File sim/run_all_gates.ps1` on Windows) and verify that all 6/6 gates exit with code 0.
2. Keep all `.ps1` scripts in `sim/` and `docs/assets/` encoded in pure 7-bit ASCII so they execute identically under Windows PowerShell 5.1 and cross-platform PowerShell 7 on Linux/macOS.
3. If physical geometry, coil coordinates, or mission masses change, regenerate illustrations with `docs/assets/generate_diagrams.ps1` and inspect the PNG outputs visually for label overlap.

## 3. Documentation Style Rules (Strict)

All Markdown documentation in this repository (`README*.md`, `docs/**/*.md`, `CONTRIBUTING.md`, `ROADMAP.md`, `cad/README.md`, issue templates) must follow neutral aerospace technical writing standards:
- Do not use em-dashes or en-dashes in prose or tables.
- Do not use exclamation marks outside Markdown image syntax (`![...`).
- Do not use emojis or decorative Unicode symbols.
- Do not use word-order inversions, short fragmented sentences, rhetorical questions, or "not X, but Y" rhetorical contrasts.
- Write plain, complete, objective technical sentences grounded in quantitative values.
- Never commit local absolute paths (`file:///`) or private session transcripts to tracked files.
