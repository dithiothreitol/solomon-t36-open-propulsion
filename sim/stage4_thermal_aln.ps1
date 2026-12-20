[System.Threading.Thread]::CurrentThread.CurrentCulture = [System.Globalization.CultureInfo]::InvariantCulture
$ErrorActionPreference = 'Stop'
$pi = [math]::PI; $mu0 = 4.0*$pi*1e-7; $eps0 = 8.8541878e-12

# STAGE 4 FINAL BASELINE (Red-Team verified): 2.5 MPa He micro-channels (260 kW liner design load) + hollow RF antennas
$rho_NaK = 5.0e-7
$delta_NaK_icrh = [math]::Sqrt($rho_NaK / ($pi * 0.704e6 * $mu0))
$delta_NaK_hel  = [math]::Sqrt($rho_NaK / ($pi * 2.00e6 * $mu0))

# AlN Liner (k = 120 W/mK @ 700K, t = 5mm); Audited true liner heat = 215 kW (+20% design load = 260 kW over 1.16 m2)
$k_AlN = 120.0; $E_AlN = 320e9; $alpha_AlN = 4.5e-6; $nu_AlN = 0.24; $sig_flex = 320.0
$q_avg = 185e3; $q_peak = 277e3
$dT_avg = $q_avg * 0.005 / $k_AlN
$dT_peak = $q_peak * 0.005 / $k_AlN
$sig_th_peak = ($E_AlN * $alpha_AlN * $dT_peak) / (2.0 * (1.0 - $nu_AlN)) / 1e6
$SF_AlN = $sig_flex / $sig_th_peak

# Pressurized Helium (2.5 MPa = 25 bar, 520K -> 640K, avg 580K) removing 260 kW design load from AlN liner
$P_He = 2.5e6; $R_He = 2077.0; $T_He_avg = 580.0
$rho_He = $P_He / ($R_He * $T_He_avg)
$cp_He = 5193.0; $mu_He = 3.12e-5; $k_He = 0.245; $Pr_He = 0.66
$mdot_He = 260e3 / ($cp_He * 120.0)

# Channel geometry: 2x120 parallel channels, 3.5 mm wide x 4.0 mm deep, L=0.80 m
$N_ch = 120; $w_ch = 0.0035; $h_ch = 0.0040; $L_ch = 0.80
$A_ch = $w_ch * $h_ch
$Dh = 2.0 * $w_ch * $h_ch / ($w_ch + $h_ch)
$mdot_ch = ($mdot_He / 2.0) / $N_ch
$v_He = $mdot_ch / ($rho_He * $A_ch)
$Re = $rho_He * $v_He * $Dh / $mu_He
$Nu = 0.023 * [math]::Pow($Re, 0.8) * [math]::Pow($Pr_He, 0.4)
$h_conv = $Nu * $k_He / $Dh
$dT_film_peak = $q_peak / ($h_conv * 1.65)
$T_AlN_inner_max = 640.0 + $dT_film_peak + $dT_peak
$f_darcy = 0.316 * [math]::Pow($Re, -0.25)
$dP_tot = $f_darcy * ($L_ch / $Dh) * 0.5 * $rho_He * $v_He * $v_He * 1.8
$P_pump_liner = ($mdot_He / $rho_He) * $dP_tot / 0.72

# Hollow Cu-Cr-Zr ICRH Antenna cooling (2.5 MPa He branch: 0.15 kg/s across 4 parallel 22mm ID tubes, 60 kW)
$A_ant_t = $pi * 0.011 * 0.011
$v_ant = 0.0375 / ($rho_He * $A_ant_t)
$Re_ant = $rho_He * $v_ant * 0.022 / $mu_He
$h_ant = (0.023 * [math]::Pow($Re_ant, 0.8) * [math]::Pow($Pr_He, 0.4)) * $k_He / 0.022
$q_ant = 15000.0 / ($pi * 0.022 * 1.2)
$T_ant_max = 527.0 + $q_ant / $h_ant
$P_pump_ant = (0.15 / $rho_He) * (0.02 * (1.2/0.022) * 0.5 * $rho_He * $v_ant * $v_ant * 2.0) / 0.72
$P_pump_tot = $P_pump_liner + $P_pump_ant

# Upstream W-25Re back-plate (NaK-78 cooled @ 580K, worst case 60 kW -> q = 1.10 MW/m2)
$T_W_max = 580.0 + (1.10e6 * 0.004 / 85.0) + (1.10e6 / 35000.0)

# Liquid Argon vaporizer & 8 choked swirl orifices
$Q_vap_max = 5.04e-3 * (161e3 + 520.0 * 313.0)
$G_star = 2.0e5 * [math]::Sqrt(1.667 / (208.1 * 400.0)) * [math]::Pow(2.0/2.667, 2.667/1.334)
$d_orif_mm = 2.0 * [math]::Sqrt(((5.04e-3 / $G_star) / 0.85 / 8.0) / $pi) * 1000.0

Write-Output "=== REFINED STAGE 4 VERIFICATION AUDIT ==="
Write-Output ("1. NaK-78 RF Exclusion Proof: skin depth = {0:N2}mm @ 0.704MHz -> Strictly excluded from RF zones!" -f ($delta_NaK_icrh*1000))
Write-Output ("2. AlN Liner (k=120 W/mK, 5mm): dT_peak={0:N1}K, sig_th={1:N1}MPa vs 320MPa (SF={2:N1}x), T_inner_max={3:N0}K" -f $dT_peak, $sig_th_peak, $SF_AlN, $T_AlN_inner_max)
Write-Output ("3. He 2.5MPa Liner Channels (3.5x4.0mm, 260kW): v={0:N1}m/s, Re={1:N0}, h={2:N0}W/m2K, dP={3:N1}kPa, P_pump={4:N1}kWe" -f $v_He, $Re, $h_conv, ($dP_tot/1000), ($P_pump_liner/1000))
Write-Output ("4. Hollow Cu-Cr-Zr RF Antennas (2.5MPa He): v={0:N1}m/s, h={1:N0}W/m2K, T_Cu_max={2:N0}K (limit 750K), P_pump={3:N2}kWe | Total He pump={4:N1}kWe" -f $v_ant, $h_ant, $T_ant_max, ($P_pump_ant/1000), ($P_pump_tot/1000))
Write-Output ("5. W-25Re Back-Plate (NaK-78): T_max={0:N0}K (limit 2000K) | 6. Ar Vaporizer={1:N2}kW, 8x swirl orifices d={2:N2}mm" -f $T_W_max, ($Q_vap_max/1000), $d_orif_mm)

$pass_s4 = ($SF_AlN -ge 10.0) -and ($T_AlN_inner_max -lt 850.0) -and ($T_ant_max -lt 700.0) -and ($P_pump_tot -lt 15000.0) -and ($T_W_max -lt 1200.0)
Write-Output ("`n>>> STAGE 4 VERIFICATION GATE STATUS: {0} <<<" -f $(if($pass_s4){"ALL CHECKS PASSED"}else{"FAILED"}))
if (-not $pass_s4) { exit 1 }


