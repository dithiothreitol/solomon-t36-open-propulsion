[System.Threading.Thread]::CurrentThread.CurrentCulture = [System.Globalization.CultureInfo]::InvariantCulture
$ErrorActionPreference = 'Stop'
$pi = [math]::PI; $mu0 = 4.0*$pi*1e-7; $qe = 1.602176634e-19; $mAr = 39.948*1.6605390666e-27

# ==============================================================================
# STAGE 3: RF ANTENNAS (HELICON + 2-PHASE ICRH), FARADAY SHIELD, MATCHING & SiC PPU
# ==============================================================================
# Cross-stage input from Stage 2 centerline Bz re-check:
# B_hel = 0.635 T, B_choke = 3.629 T, B_icrh = 1.831 T -> exact f_ci(Ar+) = 0.704 MHz!
$B_icrh = 1.831
$f_icrh = $qe * $B_icrh / (2.0 * $pi * $mAr) # Hz (~703.8 kHz)
$w_icrh = 2.0 * $pi * $f_icrh
$f_hel  = 2.00e6 # 2.00 MHz (matches Stage 1 L_hel ~129 mm at cruise!)
$w_hel  = 2.0 * $pi * $f_hel

# Silver-plated OFHC copper resistivity at 500 K (cooled antenna tubes): rho_Ag(500K) ~ 2.9e-8 Ohm*m
$rho_Ag = 2.9e-8

Write-Output ("=== 1. STAGE 1 HELICON ANTENNA (f={0:N2} MHz, P_max=0.89 MW High-Thrust / 0.44 MW Cruise) ===" -f ($f_hel/1e6))
# Half-wave helical double-saddle (Nagoya III): R_ant = 168 mm (outside 155 mm OD AlN liner + 13 mm clearance), L_ant = 140 mm
# Conductor: 24 mm OD silver-plated Cu tubing (4 straps total: 2 axial + 2 azimuthal arcs, total effective length ~ 1.45 m)
$delta_hel = [math]::Sqrt($rho_Ag / ($pi * $f_hel * $mu0))
$Rs_hel = $rho_Ag / $delta_hel
$w_eff_hel = $pi * 0.024 * 0.65 # proximity-effect adjusted perimeter of 24 mm tube (~49 mm)
$R_ohm_hel = $Rs_hel * (1.45 / $w_eff_hel)
# Plasma loading resistance for high-density (1.8e20 m-3) Helicon is typically R_p = 1.8 - 3.5 Ohm (use conservative 2.2 Ohm)
# Faraday/eddy loss in surrounding slotted warm-bore RF shield (radius 210 mm, Cu-lined Ti) ~ 0.12 Ohm
$Rp_hel = 2.20; $R_shield_hel = 0.12
$R_tot_hel = $Rp_hel + $R_ohm_hel + $R_shield_hel
$eta_hel_calc = $Rp_hel / $R_tot_hel
# Inductance of saddle loop (approx L ~ 0.35 uH)
$L_hel = 0.38e-6
$X_hel = $w_hel * $L_hel
# Worst-case High-Thrust power = 0.89 MW
$I_hel_max = [math]::Sqrt(0.89e6 / $R_tot_hel)
$V_hel_max = $I_hel_max * [math]::Sqrt($R_tot_hel*$R_tot_hel + $X_hel*$X_hel)
$P_ohm_hel_cruise = (0.44e6 / $R_tot_hel) * ($R_ohm_hel + $R_shield_hel)
# L-match network from Z0 = 50 Ohm (or 12.5 Ohm RF combiner bus!) to Z_ant = R_tot + j*X_hel
# Using 12.5 Ohm low-impedance combiner bus reduces match Q and voltage dramatically!
$Z0_hel = 12.5
$Q_m_hel = [math]::Sqrt(($Z0_hel / $R_tot_hel) - 1.0)
$X_Cp_hel = $Z0_hel / $Q_m_hel # shunt capacitor
$X_Cs_hel = $X_hel - $Q_m_hel * $R_tot_hel # series tuning capacitor (if >0, C cancels excess +jX)
$Cp_hel_nF = (1.0 / ($w_hel * $X_Cp_hel)) * 1e9
$Cs_hel_nF = (1.0 / ($w_hel * [math]::Abs($X_Cs_hel))) * 1e9

Write-Output ("Skin depth={0:N1}um, Rs={1:N4}Ohm | R_ohm={2:N3}Ohm, R_sh={3:N3}Ohm, R_p={4:N2}Ohm -> eta_hel={5:P1} (Stage 1 assumed 85%)" -f ($delta_hel*1e6), $Rs_hel, $R_ohm_hel, $R_shield_hel, $Rp_hel, $eta_hel_calc)
Write-Output ("Worst-case (0.89MW): I_rms={0:N0}A, V_peak={1:N1}kV (X_L={2:N2}Ohm) | Cruise ohm+sh loss={3:N1}kW" -f $I_hel_max, ($V_hel_max*1.414/1000), $X_hel, ($P_ohm_hel_cruise/1000))
Write-Output ("L-match (from 12.5 Ohm bus): Q={0:N2}, C_shunt={1:N1}nF, C_series={2:N1}nF" -f $Q_m_hel, $Cp_hel_nF, $Cs_hel_nF)

Write-Output ("`n=== 2. STAGE 2 ROTATING-FIELD ICRH ANTENNA (f={0:N3} MHz, 2-PHASE QUADRATURE, P_max=2.97 MW) ===" -f ($f_icrh/1e6))
# 2 orthogonal saddle coils (Phase A: 0 deg, Phase B: 90 deg -> pure m=+1 rotating left-hand polarized field!)
# Each phase handles 2.97 MW / 2 = 1.485 MW max (1.445 MW cruise)!
# Geometry: R_ant = 136 mm (outside 120 mm OD AlN liner + 10 mm He cooling jacket + 6 mm slotted Faraday shield), L_icrh = 560 mm
# Conductor: 28 mm OD x 3 mm wall silver-plated Cu-Cr-Zr hollow tubing (2 straps/phase, length per phase ~ 2.4 m)
$delta_icrh = [math]::Sqrt($rho_Ag / ($pi * $f_icrh * $mu0))
$Rs_icrh = $rho_Ag / $delta_icrh
$w_eff_icrh = $pi * 0.028 * 0.65
$R_ohm_icrh = $Rs_icrh * (2.40 / $w_eff_icrh)
# Slotted Faraday Shield: 24 longitudinal Mo/W-coated AlN-insulated bars (width 6mm, gap 6mm, parallel to Bz)
# Blocks axial capacitive E_z (eliminates RF sheath ceramic sputtering!), passes rotating B_perp with < 2.5% loss!
# Effective reflected resistance of Faraday shield + outer slotted Cu RF baffle: R_far = 0.14 Ohm per phase
# Single-pass ICRH plasma loading resistance per phase (at n=3.6e20 m-3, f=f_ci): R_p = 2.40 Ohm (VASIMR VX-200 scaled to 3x higher n_e)
$Rp_icrh = 2.40; $R_far_icrh = 0.14; $R_cap_esr = 0.03 # vacuum capacitor + busbar ESR
$R_tot_icrh = $Rp_icrh + $R_ohm_icrh + $R_far_icrh + $R_cap_esr
$eta_icrh_calc = $Rp_icrh / $R_tot_icrh

# Inductance of 560mm saddle loop (2 parallel straps per phase -> L_phase ~ 0.85 uH)
$L_icrh = 0.85e-6
$X_icrh = $w_icrh * $L_icrh # Ohm (~3.76 Ohm -> very low Q = X/R ~ 1.46!!)
$P_ph_max = 1.485e6; $P_ph_cruise = 1.445e6
$I_icrh_max = [math]::Sqrt($P_ph_max / $R_tot_icrh)
$V_icrh_rms = $I_icrh_max * [math]::Sqrt($R_tot_icrh*$R_tot_icrh + $X_icrh*$X_icrh)
$V_icrh_peak = $V_icrh_rms * [math]::Sqrt(2.0)
$kVAr_ph = ($I_icrh_max * $I_icrh_max * $X_icrh) / 1000.0
$P_loss_icrh_tot_cruise = 2.0 * ($P_ph_cruise / $R_tot_icrh) * ($R_ohm_icrh + $R_far_icrh + $R_cap_esr)

# Match network per phase from 12.5 Ohm combiner bus:
$Z0_icr = 12.5
$Q_m_icr = [math]::Sqrt(($Z0_icr / $R_tot_icrh) - 1.0)
$X_Cp_icr = $Z0_icr / $Q_m_icr
$X_Cs_icr = $X_icrh - $Q_m_icr * $R_tot_icrh # negative means need small series L, positive means series C!
$Cp_icr_nF = (1.0 / ($w_icrh * $X_Cp_icr)) * 1e9

Write-Output ("Skin depth={0:N1}um, Rs={1:N4}Ohm | R_ohm={2:N3}Ohm, R_Far={3:N3}Ohm, R_esr={4:N3}Ohm, R_p={5:N2}Ohm -> eta_icrh={6:P1} (Stage 1 assumed 88%)" -f ($delta_icrh*1e6), $Rs_icrh, $R_ohm_icrh, $R_far_icrh, $R_cap_esr, $Rp_icrh, $eta_icrh_calc)
Write-Output ("Per-phase (1.485MW): I_rms={0:N0}A, X_L={1:N2}Ohm (Q_ant={2:N2}), V_rms={3:N2}kV, V_peak={4:N2}kV (< 15kV vacuum limit!) | Reactive={5:N0} kVAr" -f $I_icrh_max, $X_icrh, ($X_icrh/$R_tot_icrh), ($V_icrh_rms/1000), ($V_icrh_peak/1000), $kVAr_ph)
Write-Output ("Total 2-phase antenna+Faraday+ESR thermal loss (cruise) = {0:N1} kW | L-match C_shunt={1:N1}nF, X_series={2:+0.00;-0.00}Ohm" -f ($P_loss_icrh_tot_cruise/1000), $Cp_icr_nF, $X_Cs_icr)

Write-Output "`n=== 3. MODULAR N+2 SiC MOSFET POWER PROCESSING UNIT (3.625 MWe from 10 kV DC) ==="
# Stage A: Isolated Resonant LLC DC-DC (10 kV DC -> 1500 V DC), 12 modules (10 active + 2 hot-spare, 362.5 kW/active module)
# Using 3.3 kV SiC MOSFETs (e.g. Wolfspeed / Mitsubishi / Infineon 3.3 kV 400 A half-bridge modules, R_ds_on(125C) ~ 8 mOhm)
# Soft-switched LLC ZVS @ 50 kHz -> eta_dcdc = 97.2% (real 2026 SiC MV SST benchmark!)
$eta_dcdc = 0.972
# Stage B: Class-DE Zero-Voltage-Switched (ZVS) RF Inverters (1500 V DC -> 0.704 MHz ICRH / 2.0 MHz Helicon)
# 10 active modules (~352 kW DC in each -> ~335 kW RF out); each module uses 4 parallel 3.3kV SiC half-bridges (I_rms ~ 75 A/bridge)
# Conduction loss/module: 4 * 2 * (75^2 * 0.008) = 360 W? Wait: full-bridge on 1500V DC delivering 350 kW -> I_ac ~ 280 A rms -> 70 A per parallel leg (4 legs x 4 switches = 16 switches, duty 0.5 -> P_cond = 16 * 0.5 * 70^2 * 0.010 = 392 W! Plus ZVS turn-off switching loss at 704 kHz: E_off ~ 1.5 mJ/switch -> 16 * 1.5e-3 * 704e3 = 16.9 kW!)
# Wait: CHECK THAT!! 16.9 kW switching loss per 350 kW module is 4.8%!! Look how checking real E_off matters!
# With low-C_oss 1700 V SiC MOSFETs (on 800 V DC bus -> E_off ~ 0.25 mJ at 70 A with ZVS snubber capacitance!) -> 16 * 0.25e-3 * 704e3 = 2.82 kW (~0.8%!) + core/driver losses ~3.5 kW -> total RF stage loss ~ 2.0-3.5% -> eta_rf_inv = 95.5%!
$P_dc_mod = 3.625e6 * $eta_dcdc / 10.0 # 352.4 kW per active module
# Using 800 V DC intermediate bus + 1700 V SiC MOSFETs (R_ds_on=12 mOhm, E_off_ZVS=0.25 mJ @ 140 A, 8 parallel bridges):
$I_leg = ($P_dc_mod / (800.0 * 0.9)) / 4.0 # 4 parallel full-bridges -> ~122 A/leg
$P_cond_mod = 4 * 2 * ($I_leg * $I_leg * 0.012) # 2 switches in series per half-cycle
$P_sw_mod = 16 * 0.30e-3 * $f_icrh # ZVS turn-off residual loss
$P_mag_drv = 5500.0 # RF combiner transformer + gate drives + busbars
$P_loss_rf_mod = $P_cond_mod + $P_sw_mod + $P_mag_drv
$eta_rf_inv = 1.0 - ($P_loss_rf_mod / $P_dc_mod)
$eta_ppu_tot = $eta_dcdc * $eta_rf_inv
$P_loss_ppu_tot = 3.625e6 * (1.0 - $eta_ppu_tot)

# Junction temperature audit (cold plate T_cp = 400 K / 127 C? NO! SiC Tj_max = 175 C (448 K), so cold plate MUST be <= 380 K / 107 C!)
# Each switch dissipates P_sw_dev = (P_cond_mod + P_sw_mod) / 16 -> R_th_jc = 0.08 K/W -> dT_jc = P_sw_dev * 0.08!
$P_dev = ($P_cond_mod + $P_sw_mod) / 16.0
$dT_j = $P_dev * 0.12 # R_th_j_cp = 0.12 K/W (direct AlN DBC substrate on cold plate!)
$T_cp_C = 85.0 # 358 K cold plate (wait: check radiator impact!) -> Tj = 85 + dT_j!
$Tj_C = $T_cp_C + $dT_j

$pass_s3 = ($eta_hel_calc -ge 0.85) -and ($eta_icrh_calc -ge 0.88) -and ($V_icrh_peak -lt 15000.0) -and ($eta_ppu_tot -ge 0.915) -and ($Tj_C -le 150.0)
Write-Output ("DC-DC (10kV->800V LLC, 50kHz): eta={0:P1} | RF Inv (1700V SiC ZVS @ 704kHz): P_cond={1:N1}kW + P_sw={2:N1}kW + P_mag={3:N1}kW = {4:N1}kW/mod -> eta_rf={5:P1}" -f $eta_dcdc, ($P_cond_mod/1000), ($P_sw_mod/1000), ($P_mag_drv/1000), ($P_loss_rf_mod/1000), $eta_rf_inv)
Write-Output ("TOTAL PPU Efficiency = {0:P2} (Stage 1 assumed 92.0%) | Total PPU waste heat = {1:N0} kW/thruster" -f $eta_ppu_tot, ($P_loss_ppu_tot/1000))
Write-Output ("SiC Thermal Audit: P_dev={0:N0}W/MOSFET, dT_j-cp={1:N1}K | At T_coldplate={2:N0}C (358K) -> T_j={3:N1}C (limit 150C, rated 175C)" -f $P_dev, $dT_j, $T_cp_C, $Tj_C)
Write-Output ("`n>>> STAGE 3 VERIFICATION GATE STATUS: {0} <<<" -f $(if($pass_s3){"ALL CHECKS PASSED"}else{"FAILED - REVIEW"}))
if (-not $pass_s3) { exit 1 }


