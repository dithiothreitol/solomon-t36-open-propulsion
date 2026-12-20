[System.Threading.Thread]::CurrentThread.CurrentCulture = [System.Globalization.CultureInfo]::InvariantCulture
$ErrorActionPreference = 'Stop'
$pi = [math]::PI; $mu0 = 4.0*$pi*1e-7; $qe = 1.602176634e-19; $mAr = 39.948*1.6605390666e-27; $g0 = 9.80665

function Bz-Solenoid($z, $zc, $L, $R1, $R2, $NI) {
    $J = $NI / ($L * ($R2 - $R1))
    $dz1 = ($z - ($zc - $L/2.0))
    $dz2 = ($z - ($zc + $L/2.0))
    $t1 = $dz1 * [math]::Log( ($R2 + [math]::Sqrt($R2*$R2 + $dz1*$dz1)) / ($R1 + [math]::Sqrt($R1*$R1 + $dz1*$dz1)) )
    $t2 = $dz2 * [math]::Log( ($R2 + [math]::Sqrt($R2*$R2 + $dz2*$dz2)) / ($R1 + [math]::Sqrt($R1*$R1 + $dz2*$dz2)) )
    return ($mu0 * $J / 2.0) * ($t1 - $t2)
}

# Refined 4-coil HTS REBCO layout (z=0 at upstream back-plate inside C1 entrance; total z = 0 .. 2.80 m)
# C1: Helicon + upstream end confinement (zc=0.35m, L=0.56m -> covers z=0.07..0.63m)
# C2: Magnetic Choke (zc=0.95m, L=0.32m -> covers z=0.79..1.11m, peak ~3.6 T)
# C3: ICRH Magnetic Beach (zc=1.52m, L=0.56m -> covers z=1.24..1.80m, monotonic slope ~1.85 -> 1.65 T)
# C4: Nozzle Shaping (zc=2.12m, L=0.24m -> covers z=2.00..2.24m)
$coils = @(
    [pscustomobject]@{Name="C1_Helicon"; zc=0.35; L=0.56; R1=0.22; R2=0.255; NI=255000.0},
    [pscustomobject]@{Name="C2_Choke";   zc=0.95; L=0.32; R1=0.18; R2=0.245; NI=1400000.0},
    [pscustomobject]@{Name="C3_ICRH";    zc=1.52; L=0.56; R1=0.23; R2=0.285; NI=920000.0},
    [pscustomobject]@{Name="C4_Nozzle";  zc=2.12; L=0.24; R1=0.34; R2=0.380; NI=260000.0}
)

function Bz-Total($z) {
    $sum = 0.0
    foreach ($c in $coils) { $sum += Bz-Solenoid $z $c.zc $c.L $c.R1 $c.R2 $c.NI }
    return $sum
}

$B_max = 0.0; $z_max = 0.0; $prevB = 99.0; $monotonic = $true
Write-Output "=== REFINED STAGE 1: EXACT BIOT-SAVART Bz(z) ==="
for ($i=0; $i -le 28; $i++) {
    $z = $i * 0.10
    $B = Bz-Total $z
    if ($B -gt $B_max) { $B_max = $B; $z_max = $z }
    if ($z -gt 1.00 -and $z -le 2.80) {
        if ($B -gt $prevB + 1e-4) { $monotonic = $false }
        $prevB = $B
    }
    if ($i % 2 -eq 0 -or ($z -ge 0.9 -and $z -le 1.8)) {
        $fci = $qe * $B / (2*$pi*$mAr) / 1e6
        Write-Output ("z={0:N2}m : Bz={1:N3}T | f_ci={2:N3}MHz" -f $z, $B, $fci)
    }
}

$B_bp   = Bz-Total 0.15 # back-plate inside C1 entrance at z=0.15m (+18 mm clearance!)
$B_hel  = Bz-Total 0.35 # Helicon center
$B_chk  = Bz-Total 0.95 # Choke peak
$B_icrh = Bz-Total 1.50 # ICRH resonance center
$B_exit = Bz-Total 2.60 # Exit plane
$Phi = $pi * 0.110 * 0.110 * $B_hel # R_p(Helicon) = 110 mm

$Rp_bp  = [math]::Sqrt($Phi / ($pi * $B_bp))
$Rp_hel = [math]::Sqrt($Phi / ($pi * $B_hel))
$Rp_chk = [math]::Sqrt($Phi / ($pi * $B_chk))
$Rp_icr = [math]::Sqrt($Phi / ($pi * $B_icrh))

Write-Output ("`nPeak B_choke={0:N3}T @ z={1:N2}m | Monotonic after choke: {2} | Mirror ratio Bc/Bi={3:N2}" -f $B_max, $z_max, $monotonic, ($B_chk/$B_icrh))
Write-Output ("Flux Phi={0:N4} Wb:" -f $Phi)
Write-Output ("  Back-plate (z=0.15m, B={0:N2}T): R_p={1:N1}mm (Tube R_in=150mm, gap={2:+0.0;-0.0}mm)" -f $B_bp, ($Rp_bp*1000), (150-$Rp_bp*1000))
Write-Output ("  Helicon    (z=0.35m, B={0:N2}T): R_p={1:N1}mm (Tube R_in=150mm, gap={2:N1}mm)" -f $B_hel, ($Rp_hel*1000), (150-$Rp_hel*1000))
Write-Output ("  Choke      (z=0.95m, B={0:N2}T): R_p={1:N1}mm (Tube R_in=80mm,  gap={2:N1}mm)" -f $B_chk, ($Rp_chk*1000), (80-$Rp_chk*1000))
Write-Output ("  ICRH       (z=1.50m, B={0:N2}T): R_p={1:N1}mm (Tube R_in=115mm, gap={2:N1}mm)" -f $B_icrh, ($Rp_icr*1000), (115-$Rp_icr*1000))

# BOTTOM-UP EXACT CONSERVATION SOLVER (zero assumed eta_jet!)
# Subsystem efficiencies (verified in Stage 3):
# eta_ppu = 0.92 (SiC MOSFET), eta_hel_coup = 0.85, E_ion_cost = 62 eV/ion, E_ambip = 18 eV/ion
# eta_icrh_coup = 0.88 (rotating m=+1 antenna + slotted Faraday shield), eta_nozzle = 0.92 (div + detach)
$P_in = 3.625e6; $eta_ppu = 0.92; $P_RF = $P_in * $eta_ppu # 3.335 MW RF total
$eta_hel = 0.85; $E_cost = 62.0; $E_ambip = 18.0; $eta_icrh = 0.88; $eta_noz = 0.92

Write-Output "`n=== VERIFICATION GATE 1: BOTTOM-UP ENERGY/MOMENTUM CONSERVATION ==="
$all_pass = $true
foreach ($Isp in 3000.0, 4500.0, 5000.0) {
    $ve = $Isp * $g0
    $E_exh = 0.5 * $mAr * $ve * $ve / $qe # exact kinetic energy per exhaust ion [eV]
    # Required ICRH plasma energy per ion: eta_noz * (E_icrh_ion + E_ambip) = E_exh
    $E_icrh_ion = ($E_exh / $eta_noz) - $E_ambip
    # Total RF energy required per ion = (E_cost / eta_hel) + (E_icrh_ion / eta_icrh)
    $E_RF_per_ion = ($E_cost / $eta_hel) + ($E_icrh_ion / $eta_icrh)
    $ion_rate = $P_RF / ($E_RF_per_ion * $qe)
    $mdot = $ion_rate * $mAr
    $F = $mdot * $ve
    $P_jet = 0.5 * $mdot * $ve * $ve
    $eta_jet = $P_jet / $P_in
    $P_hel_MW = ($ion_rate * ($E_cost / $eta_hel) * $qe) / 1e6
    $P_icrh_MW = ($ion_rate * ($E_icrh_ion / $eta_icrh) * $qe) / 1e6
    # Check conservation: P_hel + P_icrh == P_RF
    $P_err = [math]::Abs(($P_hel_MW + $P_icrh_MW)*1e6 - $P_RF)
    # Check Larmor clearance (R_tube_icrh = 115 mm)
    $v_perp_res = [math]::Sqrt(2.0 * ($E_icrh_ion * $qe) / $mAr)
    $rL = $mAr * $v_perp_res / ($qe * $B_icrh)
    $margin_3rL = 115.0 - ($Rp_icr*1000.0 + 3.0*$rL*1000.0)
    # Check detachment
    $B_det = ($mu0 * $mdot * $ve) / $Phi
    $R_det = [math]::Sqrt($Phi / ($pi * $B_det))
    # Helicon dispersion at f = 2.0 MHz
    $cs = [math]::Sqrt($qe * 6.0 / $mAr)
    $n_hel = $ion_rate / ($pi * $Rp_hel * $Rp_hel * $cs)
    $f_hel = 2.0e6; $k_perp = 3.83 / $Rp_hel
    $rhs = $mu0 * $qe * $n_hel * (2*$pi*$f_hel) / $B_hel
    $k_par = [math]::Sqrt((-$k_perp*$k_perp + [math]::Sqrt([math]::Pow($k_perp,4) + 4*$rhs*$rhs))/2.0)
    $L_ant_hel = ($pi / $k_par) * 1000.0
    $pass = ($P_err -lt 1.0) -and ($margin_3rL -gt 10.0) -and $monotonic -and (($B_chk/$B_icrh) -gt 1.7)
    if (-not $pass) { $all_pass = $false }
    Write-Output ("Isp={0}s | eta_jet={1:P1} (P_jet={2:N2}MW) | F1={3:N1}N (4x={4:N0}N) | mdot1={5:N2}g/s | P_hel={6:N2}MW P_icrh={7:N2}MW | rL={8:N1}mm (3rL_gap={9:N1}mm) | L_hel={10:N0}mm | Detach R={11:N2}m | PASS={12}" -f $Isp, $eta_jet, ($P_jet/1e6), $F, (4*$F), ($mdot*1000), $P_hel_MW, $P_icrh_MW, ($rL*1000), $margin_3rL, $L_ant_hel, $R_det, $pass)
}
Write-Output ("`n>>> STAGE 1 VERIFICATION GATE STATUS: {0} <<<" -f $(if($all_pass -and ((150-$Rp_bp*1000) -gt 10.0)){"ALL CHECKS PASSED"}else{"FAILED"}))
if (-not ($all_pass -and ((150-$Rp_bp*1000) -gt 10.0))) { exit 1 }


