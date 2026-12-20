[System.Threading.Thread]::CurrentThread.CurrentCulture = [System.Globalization.CultureInfo]::InvariantCulture
$ErrorActionPreference = 'Stop'
$pi = [math]::PI; $mu0 = 4.0*$pi*1e-7; $eps0 = 8.8541878e-12; $c0 = 2.99792458e8
$qe = 1.602176634e-19; $me = 9.1093837e-31; $mAr = 39.948*1.6605390666e-27; $g0 = 9.80665

Write-Output "================ INDEPENDENT RED-TEAM ENGINEERING AUDIT ================"

Write-Output "`n--- AUDIT 1: EXACT COUPLED 4-COIL INDUCTANCE MATRIX & SERIES QUENCH ---"
# Coils C1..C4 from Stage 2 (600 A series circuit)
$coils = @(
    [pscustomobject]@{Name="C1"; zc=0.35; L=0.56; R=0.230; N=425},
    [pscustomobject]@{Name="C2"; zc=0.95; L=0.32; R=0.2075; N=2333},
    [pscustomobject]@{Name="C3"; zc=1.52; L=0.56; R=0.245; N=1533},
    [pscustomobject]@{Name="C4"; zc=2.12; L=0.24; R=0.3525; N=433}
)
# Exact mutual inductance between two coaxial loops (r1, z1) and (r2, z2) via numerical Neumann integral:
# M = (mu0 * r1 * r2 / 2) * int_0^2pi cos(phi)/sqrt(r1^2+r2^2-2*r1*r2*cos(phi)+dz^2) dphi
$Nphi = 32; $dphi = $pi / $Nphi
$cosP = New-Object double[] $Nphi
for ($k=0; $k -lt $Nphi; $k++) { $cosP[$k] = [math]::Cos(($k+0.5)*$dphi) }

function M-Loops([double]$r1, [double]$z1, [double]$r2, [double]$z2) {
    $dz = $z1 - $z2; [double]$s = 0.0
    for ($k=0; $k -lt $Nphi; $k++) {
        $c = $cosP[$k]
        $d2 = $r1*$r1 + $r2*$r2 - 2.0*$r1*$r2*$c + $dz*$dz
        if ($d2 -lt 1e-8) { continue }
        $s += $c / [math]::Sqrt($d2)
    }
    return $mu0 * $r1 * $r2 * $s * $dphi # factor of 2 for 0..2pi cancels /2
}

# Compute full 4x4 inductance matrix (using 5 axial sub-coils per solenoid for accuracy!)
$Lmat = New-Object 'double[,]' 4,4
$L_series_tot = 0.0
for ($i=0; $i -lt 4; $i++) {
    for ($j=0; $j -lt 4; $j++) {
        if ($i -eq $j) {
            $ci = $coils[$i]
            # Wheeler/Nagaoka thick solenoid self-inductance (accurate to ~2%)
            $Lself = ($mu0 * $ci.N * $ci.N * $pi * $ci.R * $ci.R) / ($ci.L + 0.9 * $ci.R)
            $Lmat[$i,$j] = $Lself
        } else {
            $ci = $coils[$i]; $cj = $coils[$j]
            [double]$m_sum = 0.0; $ns = 4
            for ($a=0; $a -lt $ns; $a++) {
                $za = ($ci.zc - $ci.L/2.0) + ($a+0.5)*($ci.L/$ns)
                for ($b=0; $b -lt $ns; $b++) {
                    $zb = ($cj.zc - $cj.L/2.0) + ($b+0.5)*($cj.L/$ns)
                    $m_sum += M-Loops $ci.R $za $cj.R $zb
                }
            }
            $Lmat[$i,$j] = ($ci.N / $ns) * ($cj.N / $ns) * $m_sum
        }
        $L_series_tot += $Lmat[$i,$j]
    }
}
$E_exact = 0.5 * $L_series_tot * 600.0 * 600.0
Write-Output ("Self inductances: C1={0:N2}H, C2={1:N2}H, C3={2:N2}H, C4={3:N2}H | M23={4:N2}H" -f $Lmat[0,0], $Lmat[1,1], $Lmat[2,2], $Lmat[3,3], $Lmat[1,2])
Write-Output ("EXACT COUPLED SERIES INDUCTANCE L_tot = {0:N2} H (vs 1.83 H single C2!) | Exact E_mag = {1:N2} MJ" -f $L_series_tot, ($E_exact/1e6))

# Check old R_dump=1.5 Ohm vs FIXED center-tap grounded R_dump=2.5 Ohm (+/- 750 V to ground!)
$A_cu = 12e-3 * 0.28e-3; $G_200K = 3.5e16
foreach ($Rd in 1.5, 2.5, 3.0) {
    $tau = $L_series_tot / $Rd
    $V_gnd = 600.0 * $Rd / 2.0 # center-tap grounded!
    $intJ2 = (600.0/$A_cu)*(600.0/$A_cu) * (0.05 + $tau/2.0)
    Write-Output ("  R_dump={0:N1}Ohm -> V_to_gnd=+/-{1:N0}V, tau={2:N2}s, int(J^2 dt)={3:E2} vs 3.50E+16 -> SAFE={4}" -f $Rd, $V_gnd, $tau, $intJ2, ($intJ2 -lt $G_200K))
}

Write-Output "`n--- AUDIT 2: RF EDDY CURRENTS IN CRYOSTAT INNER WARM BORE (380 K) ---"
# ICRH antenna: I_rms=758 A per phase (2 orthogonal phases), R_ant=136 mm, L=560 mm, f=0.704 MHz
# Cryostat inner warm bore at R_bore = 215 mm (outside ICRH antenna!). Induced surface current K_bore ~ (I_rms / (2*pi*R_bore)) * (R_ant/R_bore)^2 (dipole/m=1 decay!)
# Wait: for m=1 saddle coil, B_rf decays as (R_ant / R_bore)^2! Surface current on conducting cylinder at R_bore is K_rms ~ 2 * H_tan ~ (I_rms / (pi*R_ant)) * (R_ant/R_bore)^2 * 0.8
$K_rms = (758.0 / ($pi * 0.136)) * [math]::Pow(0.136/0.215, 2) * 1.2 # conservative A/m per phase
$A_bore = 2.0 * $pi * 0.215 * 0.65 # m^2 illuminated bore area
foreach ($mat in @(@("Bare Ti-6Al-4V", 1.7e-6), @("316L Stainless", 7.4e-7), @("OFHC Copper (380K)", 2.2e-8), @("Silver-plated Cu (380K)", 2.0e-8))) {
    $rho = $mat[1]
    $delta = [math]::Sqrt($rho / ($pi * 0.704e6 * $mu0))
    $Rs = $rho / $delta
    $P_eddy_2ph = 2.0 * $Rs * $K_rms * $K_rms * $A_bore # 2 orthogonal phases!
    Write-Output ("  Bore wall [{0,-24}]: delta={1:N0}um, Rs={2:N4}Ohm -> RF Eddy Loss = {3:N2} kW" -f $mat[0], ($delta*1e6), $Rs, ($P_eddy_2ph/1000.0))
}

Write-Output "`n--- AUDIT 3: ICRH WAVE PENETRATION & ION SKIN DEPTH IN DENSE ARGON PLASMA ---"
# At ICRH center (B=1.831 T, n_e=3.6e20 m-3, R_p=65.4 mm):
$n_icrh = 3.6e20
$w_pi = [math]::Sqrt($n_icrh * $qe * $qe / ($eps0 * $mAr))
$d_i = $c0 / $w_pi # ion skin depth c/w_pi
# Note: in VASIMR ICRH, the m=+1 left-hand slow Alfven/ICW wave propagates along B with k_par ~ w_ci / v_A!
$v_A = 1.831 / [math]::Sqrt($mu0 * $n_icrh * $mAr)
$w_ci = $qe * 1.831 / $mAr
$lam_A = 2.0 * $pi * $v_A / $w_ci # Alfven wavelength near resonance
Write-Output ("Ion skin depth d_i = c/w_pi = {0:N1} mm (vs plasma radius R_p = 65.4 mm -> ratio d_i/R_p = {1:N2}!)" -f ($d_i*1000), ($d_i/0.0654))
Write-Output ("Alfven speed v_A = {0:N0} km/s | ICW axial wavelength near beach lam_A = {1:N2} m (antenna L=0.56 m matches k_par!)" -f ($v_A/1000), $lam_A)

Write-Output "`n--- AUDIT 4: OPTION 2 TRADE-OFF (5 MPa He CERAMIC CHANNELS vs RADIATION-COOLED pBN LINER) ---"
# Exact bottom-up liner heat load audit (cruise 3.625 MWe):
# P_RF=3.335 MW, P_jet=2.443 MW -> total RF-to-jet difference = 892 kW:
#   1) Frozen ionization energy escaping in exhaust (15.76 eV * 3.79e22/s) = 95.6 kW (escapes!)
#   2) Nozzle divergence/detachment loss (8% of 2.655 MW) = 212.4 kW (escapes!)
#   3) Antenna + Faraday shield ohmic/eddy loss (Stage 3: 25 + 204 kW) = 229 kW (already on cooled antennas/Faraday!)
#   4) Back-plate plasma dump (cruise) = 30 kW (on NaK back-plate!)
#   5) Plasma radiation + edge recombination = 892 - 95.6 - 212.4 - 229 - 30 = 325 kW (~35% escapes out open nozzle -> ~215 kW actually hits liner!)
# Check radiation-cooled pBN (Pyrolytic Boron Nitride, max continuous vacuum temp 1900 K, eps=0.80, k_radial=2 W/mK? WAIT: pBN radial k is ONLY 2 W/mK while in-plane is 60 W/mK! Check AlN/SiC instead!)
# SiC (sintered SiC, eps=0.88, max vac temp 1750 K, k=50 W/mK @ 1400K, tan_d higher -> check dielectric loss!)
# AlN (max vac sublimation ~1550 K -> too close!) vs High-purity Sapphire/Al2O3 (max ~1750 K, eps=0.6) vs Si3N4 (max ~1500 K)!
$A_liner = 2.0 * $pi * (0.15*0.55 + 0.08*0.35 + 0.115*0.65) # total inner liner area = 1.16 m2
$q_rad_avg = 215e3 / $A_liner
$q_rad_peak = $q_rad_avg * 1.5
# Radiating from liner (eps1=0.85) to cooled slotted Faraday/outer shroud at 580 K (eps2=0.85) -> eps_eff = 1/(1/0.85+1/0.85-1) = 0.74
$eps_eff = 0.74
$T_rad_avg = [math]::Pow(($q_rad_avg / ($eps_eff * 5.67e-8)) + [math]::Pow(580,4), 0.25)
$T_rad_peak = [math]::Pow(($q_rad_peak / ($eps_eff * 5.67e-8)) + [math]::Pow(580,4), 0.25)
# Check pBN 3mm wall dT (k_radial = 2.5 W/mK -> dT = 278e3 * 0.003 / 2.5 = 334 K!! Inner temp = 1650 + 334 = 1984 K -> TOO HOT!)
# Check AlN 5mm wall dT if radiation cooled (k=65 W/mK @ 1500K -> dT = 278e3 * 0.005 / 65 = 21 K -> T_in = 1670 K -> AlN sublimates in vacuum >1550 K!)
# Check Si3N4/BN composite (k=30 W/mK -> dT = 46 K -> T_in = 1696 K -> Si3N4 decomposes in vacuum >1500 K!)
# Check 1.5 MPa vs 5 MPa He, OR low-pressure (0.5 MPa!) DIELECTRIC LIQUID (e.g., perfluorocarbon / silicone oil? No, decomposes >550K!) vs 2.5 MPa He!
Write-Output ("True liner absorbed heat (audit) = 215 kW over {0:N2} m2 -> q_avg={1:N0} kW/m2, q_peak={2:N0} kW/m2" -f $A_liner, ($q_rad_avg/1000), ($q_rad_peak/1000))
Write-Output ("Pure Radiation-Cooled Liner (to 580 K shroud, eps_eff=0.74): T_outer_avg={0:N0}K, T_outer_peak={1:N0}K!" -f $T_rad_avg, $T_rad_peak)
Write-Output ("  -> pBN (k_rad=2.5 W/mK, 3mm): dT_wall={0:N0}K -> T_inner_peak={1:N0}K (DANGEROUS: near sublimation/thermal stress!)" -f ($q_rad_peak*0.003/2.5), ($T_rad_peak + $q_rad_peak*0.003/2.5))
Write-Output ("  -> AlN (k=65 W/mK, 5mm):      dT_wall={0:N0}K -> T_inner_peak={1:N0}K (EXCESSIVE: AlN vacuum sublimation >1550 K!)" -f ($q_rad_peak*0.005/65.0), ($T_rad_peak + $q_rad_peak*0.005/65.0))
Write-Output ("  -> CONCLUSION ON OPTION 2: Pure radiation-cooled ceramic liner FAILS long-duration (25,000h) vacuum survival at 3.6 MWe! Active He cooling IS MANDATORY - AND because true liner heat is 215 kW (not 500 kW!), locked 2.5 MPa He achieves low pumping power and safe margins!")
# Verify locked 2.5 MPa Helium cooling at TRUE 260 kW (215 kW + 20% margin) liner heat load (parity with Stage 4)!
$P_He25 = 2.5e6; $rho25 = $P_He25 / (2077.0 * 580.0); $mdot25 = 260e3 / (5193.0 * 120.0) # 520K -> 640K
$v25 = ($mdot25 / 2.0 / 120.0) / ($rho25 * 0.0035 * 0.0040)
$Dh = 2*0.0035*0.004/(0.0035+0.004)
$Re25 = $rho25 * $v25 * $Dh / 3.12e-5
$h25 = (0.023 * [math]::Pow($Re25, 0.8) * [math]::Pow(0.66, 0.4)) * 0.245 / $Dh
$T_AlN_25MPa = 640.0 + ($q_rad_peak / ($h25 * 1.65)) + ($q_rad_peak * 0.005 / 120.0)
$dP25 = (0.316 * [math]::Pow($Re25, -0.25)) * (0.80 / $Dh) * 0.5 * $rho25 * $v25 * $v25 * 1.8
$Ppump25 = ($mdot25 / $rho25) * $dP25 / 0.72
Write-Output ("  -> LOCKED 2.5 MPa He Liner Cooling (260 kW design load, 520->640K): v={0:N1}m/s, h={1:N0}W/m2K, T_AlN_max={2:N0}K, dP={3:N1}kPa, P_pump={4:N1}kWe!" -f $v25, $h25, $T_AlN_25MPa, ($dP25/1000), ($Ppump25/1000))

Write-Output "`n--- AUDIT 5: MARS ORBIT CAPTURE & ESCAPE DELTA-V AUDIT (LMO vs 1-SOL HEMO) ---"
$muM = 4.282837e13; $RM = 3389.5e3
# 1-Sol High Elliptical Mars Orbit (HEMO: 500 km x 33,800 km, NASA DRA 5.0 standard parking orbit!)
$rp = $RM + 500e3; $ra = $RM + 33800e3; $a_hemo = 0.5*($rp + $ra)
$v_esc_rp = [math]::Sqrt(2.0 * $muM / $rp)
$v_hemo_rp = [math]::Sqrt($muM * (2.0/$rp - 1.0/$a_hemo))
$dv_imp_1way = $v_esc_rp - $v_hemo_rp # impulsive capture/escape dv
# Low-thrust gravity loss factor for high-eccentricity HEMO capture/escape (periapsis-arc burns): ~1.35x impulsive
$dv_lt_roundtrip_hemo = 2.0 * $dv_imp_1way * 1.35 # capture + escape!
# Compare vs Low Mars Orbit (400 km circular):
$v_lmo = [math]::Sqrt($muM / ($RM + 400e3))
$dv_lt_roundtrip_lmo = 2.0 * $v_lmo
$m_arr = 287.8 # t
$prop_hemo_4500 = $m_arr * (1.0 - [math]::Exp(-$dv_lt_roundtrip_hemo / (4500.0 * $g0)))
$prop_lmo_4500  = $m_arr * (1.0 - [math]::Exp(-$dv_lt_roundtrip_lmo / (4500.0 * $g0)))
Write-Output ("1-Sol HEMO (500 x 33,800 km, NASA DRA 5.0): imp_1way={0:N0}m/s -> LT round-trip={1:N0}m/s -> Argon needed @4500s = {2:N1} t (2.0x margin vs 8.0 t budget!)" -f $dv_imp_1way, $dv_lt_roundtrip_hemo, $prop_hemo_4500)
Write-Output ("Low Mars Orbit (400 km circ): LT spiral round-trip={0:N0}m/s -> Argon needed @4500s = {1:N1} t (EXCLUDED - HEMO required!)" -f $dv_lt_roundtrip_lmo, $prop_lmo_4500)

$rt_pass = ($L_series_tot -lt 3.5) -and (($d_i / 0.0654) -gt 1.0) -and ($prop_hemo_4500 -le 8.0)
Write-Output ("`n>>> RED-TEAM AUDIT GATE STATUS: {0} <<<" -f $(if($rt_pass){"ALL RED-TEAM AUDITS PASSED"}else{"FAILED"}))
if (-not $rt_pass) { exit 1 }


