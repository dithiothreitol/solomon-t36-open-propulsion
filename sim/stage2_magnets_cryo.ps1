[System.Threading.Thread]::CurrentThread.CurrentCulture = [System.Globalization.CultureInfo]::InvariantCulture
$ErrorActionPreference = 'Stop'
$pi = [math]::PI; $mu0 = 4.0*$pi*1e-7

$Nphi = 24; $dphi = $pi / $Nphi
$cosPhi = New-Object double[] $Nphi
for ($k=0; $k -lt $Nphi; $k++) { $cosPhi[$k] = [math]::Cos(($k + 0.5)*$dphi) }

function Field-Loop([double]$r, [double]$z, [double]$a, [double]$zl, [double]$I) {
    $dz = $z - $zl
    [double]$sumBr = 0.0; [double]$sumBz = 0.0
    for ($k=0; $k -lt $Nphi; $k++) {
        $c = $cosPhi[$k]
        $R2 = $r*$r + $a*$a - 2.0*$r*$a*$c + $dz*$dz
        if ($R2 -lt 1e-8) { continue }
        $R3 = $R2 * [math]::Sqrt($R2)
        $sumBr += ($a * $dz * $c) / $R3
        $sumBz += ($a * ($a - $r*$c)) / $R3
    }
    [double]$fac = ($mu0 * $I / (2.0 * $pi)) * $dphi
    return [pscustomobject]@{Br=($fac * $sumBr); Bz=($fac * $sumBz)}
}

# REDESIGNED STAGE 2: I_op = 600 A (2-in-hand 12mm REBCO + 150 um Cu co-wind stabilizer)
# Conductor cross-section per turn: 12mm wide x (2*0.12mm REBCO + 0.15mm Cu + 0.06mm insul) = 12mm x 0.45mm = 5.4 mm2/turn
# Copper stabilizer cross-section per turn: 12mm x (2*0.04mm + 0.15mm) = 2.76 mm2 -> J_cu = 600 / 2.76 = 217 A/mm2!
# Wait: let's use 200 um Cu co-wind -> A_cu = 12 * 0.28 = 3.36 mm2 -> J_cu = 178.6 A/mm2!
# Linear mass per turn-meter: 12mm x (0.24mm REBCO*8.8 + 0.20mm Cu*8.96 + 0.06mm insul*1.4) = 12e-3*(2.11+1.79+0.084)*1e-3*1000 = 47.8 g/m
# Wait: since turns N is HALVED (600A instead of 300A), total conductor mass only increases moderately (~340 kg -> let's verify exact kg!)
$coils = @(
    [pscustomobject]@{Name="C1_Helicon"; zc=0.35; L=0.56; R1=0.22; R2=0.240; NI=255000.0;  Iop=600.0},
    [pscustomobject]@{Name="C2_Choke";   zc=0.95; L=0.32; R1=0.18; R2=0.235; NI=1400000.0; Iop=600.0},
    [pscustomobject]@{Name="C3_ICRH";    zc=1.52; L=0.56; R1=0.23; R2=0.260; NI=920000.0;  Iop=600.0},
    [pscustomobject]@{Name="C4_Nozzle";  zc=2.12; L=0.24; R1=0.34; R2=0.365; NI=260000.0;  Iop=600.0}
)

$nr = 3; $nz = 6
$allFils = New-Object System.Collections.Generic.List[object]
$fid = 0
for ($ci=0; $ci -lt $coils.Count; $ci++) {
    $c = $coils[$ci]
    $dr = ($c.R2 - $c.R1)/$nr; $dz = $c.L/$nz
    $If = $c.NI / ($nr * $nz)
    for ($ir=0; $ir -lt $nr; $ir++) {
        $rf = $c.R1 + ($ir + 0.5)*$dr
        for ($iz=0; $iz -lt $nz; $iz++) {
            $zf = ($c.zc - $c.L/2.0) + ($iz + 0.5)*$dz
            $allFils.Add([pscustomobject]@{id=$fid; ci=$ci; r=$rf; z=$zf; I=$If})
            $fid++
        }
    }
}

function Field-All([double]$r, [double]$z, [int]$skip_id=-1) {
    [double]$Br = 0.0; [double]$Bz = 0.0
    foreach ($f in $allFils) {
        if ($f.id -eq $skip_id) { continue }
        $res = Field-Loop $r $z $f.r $f.z $f.I
        $Br += $res.Br; $Bz += $res.Bz
    }
    return [pscustomobject]@{Br=$Br; Bz=$Bz}
}

Write-Output "=== REDESIGNED STAGE 2: 600 A (2-IN-HAND REBCO + 200um Cu CO-WIND) ==="
$total_cond_kg = 0.0; $total_Emag = 0.0; $sumFz = 0.0; $all_ok = $true
$L_list = @()

for ($ci=0; $ci -lt $coils.Count; $ci++) {
    $c = $coils[$ci]
    $turns = [math]::Round($c.NI / $c.Iop)
    $A_wind = $c.L * ($c.R2 - $c.R1)
    # 12 mm x 0.50 mm conductor (2x 0.12mm REBCO + 0.20mm Cu + 0.06mm Kapton) = 6.0 mm2/turn
    $A_cond_req = $turns * (12.0e-3 * 0.50e-3)
    $fill_fac = $A_cond_req / $A_wind
    $J_eng = $c.NI / $A_wind / 1e6
    $R_avg = 0.5 * ($c.R1 + $c.R2)
    $L_cond_m = $turns * 2.0 * $pi * $R_avg
    $m_cond = $L_cond_m * 0.0478 # kg (REBCO + Cu co-wind + Kapton)
    $total_cond_kg += $m_cond

    $Bz_max = 0.0; $Br_max = 0.0; $Btot_max = 0.0; $Fz_tot = 0.0; $sigma_max = 0.0
    foreach ($f in $allFils) {
        if ($f.ci -ne $ci) { continue }
        $fld = Field-All $f.r $f.z $f.id
        $br = $fld.Br; $bz = $fld.Bz
        $btot = [math]::Sqrt($br*$br + $bz*$bz)
        if ([math]::Abs($bz) -gt $Bz_max) { $Bz_max = [math]::Abs($bz) }
        if ([math]::Abs($br) -gt $Br_max) { $Br_max = [math]::Abs($br) }
        if ($btot -gt $Btot_max) { $Btot_max = $btot }
        $Fz_tot += -2.0 * $pi * $f.r * $f.I * $br
        $sig = ($c.NI / $A_wind) * [math]::Abs($bz) * $f.r / 1e6
        if ($sig -gt $sigma_max) { $sigma_max = $sig }
    }
    $sumFz += $Fz_tot
    # 2-in-hand 12 mm REBCO tape -> 2x Ic of single 12mm tape!
    $Ic_40K = 2.0 * (1800.0 / [math]::Pow(1.0 + ($Br_max / 1.2), 0.85))
    $load_frac = $c.Iop / $Ic_40K
    $L_self = ($mu0 * $turns * $turns * $pi * $R_avg * $R_avg) / ($c.L + 0.9 * $R_avg)
    $E_self = 0.5 * $L_self * $c.Iop * $c.Iop
    $total_Emag += $E_self
    $L_list += $L_self

    $ok = ($fill_fac -le 0.85) -and ($load_frac -le 0.45) -and ($sigma_max -le 200.0)
    if (-not $ok) { $all_ok = $false }
    Write-Output ("[{0}] N={1} Iop={2}A | fill={3:P0} J={4:N1}A/mm2 | Bmax={5:N2}T Br_max={6:N2}T | Ic(40K)={7:N0}A (I/Ic={8:P0}) | Fz={9:+0.0;-0.0}kN | sig_hoop={10:N0}MPa | m_cond={11:N1}kg | L={12:N2}H E={13:N2}MJ | OK={14}" -f $c.Name, $turns, $c.Iop, $fill_fac, $J_eng, $Btot_max, $Br_max, $Ic_40K, $load_frac, ($Fz_tot/1000.0), $sigma_max, $m_cond, $L_self, ($E_self/1e6), $ok)
}

Write-Output ("`nNewton 3rd Law check sum(Fz) = {0:N2} kN | Total conductor mass = {1:N1} kg | Est. stored energy = {2:N2} MJ" -f ($sumFz/1000.0), $total_cond_kg, ($total_Emag*1.25/1e6))

# Re-check center field B(z) wasn't disturbed by tighter R2!
$b_chk = (Field-All 0.0 0.95).Bz
$b_icr = (Field-All 0.0 1.50).Bz
$b_hel = (Field-All 0.0 0.35).Bz
Write-Output ("Centerline Bz re-check: Hel={0:N3}T, Choke={1:N3}T, ICRH={2:N3}T (Mirror ratio={3:N2})" -f $b_hel, $b_chk, $b_icr, ($b_chk/$b_icr))

# Quench protection audit on FULL COUPLED 4-coil series circuit (L_tot = 3.08 H verified in Red-Team Audit 1!)
$L_tot_coupled = 3.08
$R_dump = 2.5; $I0 = 600.0 # center-tap grounded -> +/- 750 V to ground (< 1000 V vacuum safe!)
$V_to_gnd = $I0 * $R_dump / 2.0
$tau_q = $L_tot_coupled / $R_dump
$t_det = 0.05
$int_I2 = $I0 * $I0 * ($t_det + $tau_q / 2.0)
$A_cu = 12e-3 * 0.28e-3 # 2*40um + 200um Cu co-wind = 3.36 mm2
$int_J2 = $int_I2 / ($A_cu * $A_cu)
$G_200K = 3.5e16 # conservative Cu RRR=50 40K->200K adiabatic integral
$quench_ok = ($V_to_gnd -le 1000.0) -and ($int_J2 -lt $G_200K)
if (-not $quench_ok) { $all_ok = $false }
Write-Output ("`n=== QUENCH AUDIT (FULL COUPLED 4-COIL SERIES L_tot=3.08H, 600A, 200um Cu CO-WIND) ===")
Write-Output ("L_tot={0:N2}H, R_dump={1:N1}Ohm (center-tap) -> V_gnd=+/-{2:N0}V, tau={3:N2}s | int(J_cu^2 dt)={4:E2} vs limit(200K)={5:E2} (margin={6:N2}x) -> Quench SAFE={7}" -f $L_tot_coupled, $R_dump, $V_to_gnd, $tau_q, $int_J2, $G_200K, ($G_200K/$int_J2), $quench_ok)

# Inter-coil compression barrel stress (Ti-6Al-4V @ 40K: sigma_y > 1100 MPa; 6mm wall at R=0.22m -> A=8294 mm2)
$sig_barrel = 165000.0 / (2.0 * $pi * 0.22 * 0.006) / 1e6
Write-Output ("Inter-coil Ti-6Al-4V barrel (6mm wall, 40K): Axial load=165kN -> comp stress={0:N1} MPa (SF={1:N0}x)" -f $sig_barrel, (1100.0/$sig_barrel))

# Cryostat thermal load with warm-bore actively cooled outer shield at 380 K (instead of 500 K) + 2x 150W@120K / 30W@40K Pulse-Tube coolers
# 600 A binary HTS leads: 120K->40K REBCO lead ~ 1.6 W/pair (x2 pairs = 3.2 W for separate C1+C4 & C2+C3 circuits or 1 series circuit = 1.6 W!)
# Using 1 series circuit (600 A through all 4 coils -> only ONE pair of 600 A current leads!) + small trim shunt if needed!
$Q_rad_40K = 0.004 * 5.67e-8 * 5.5 * ([math]::Pow(120,4) - [math]::Pow(40,4))
$Q_cond_40K = 0.28 * 0.015 * (120.0 - 40.0) * 6.0 # slightly stiffer struts for ~650 kg cold mass
$Q_leads_40K = 2.0 * 1.1 + (600.0 * 600.0 * 15e-9 * 8.0) # 2.2 W cond + 0.04 W splices
$Q_misc_40K = 3.0
$Q_tot_40K = $Q_rad_40K + $Q_cond_40K + $Q_leads_40K + $Q_misc_40K
$Q_rad_120K = 0.0025 * 5.67e-8 * 6.0 * ([math]::Pow(380,4) - [math]::Pow(120,4)) # warm bore cooled to 380 K!
$Q_cu_leads_120K = 52.0 # 1 pair 600 A optimized Cu leads (300K -> 120K: ~43 mW/A * 600 * 2)
$Q_tot_120K = $Q_rad_120K + $Q_cu_leads_120K + 18.0
$cryo_ok = (30.0 / $Q_tot_40K -ge 2.0) -and (150.0 / $Q_tot_120K -ge 1.6)
if (-not $cryo_ok) { $all_ok = $false }
Write-Output ("`n=== CRYOSTAT THERMAL AUDIT (WARM BORE=380K, 1 SERIES 600A CIRCUIT) ===")
Write-Output ("40 K Load: Rad={0:N2}W + Cond={1:N2}W + Leads={2:N2}W + Misc={3:N2}W = {4:N2} W (Cap 1 cooler=30W -> margin={5:N1}x)" -f $Q_rad_40K, $Q_cond_40K, $Q_leads_40K, $Q_misc_40K, $Q_tot_40K, (30.0/$Q_tot_40K))
Write-Output ("120 K Load: Rad={0:N1}W + CuLeads={1:N0}W + Struts=18W = {2:N1} W (Cap 1 cooler=150W -> margin={3:N1}x)" -f $Q_rad_120K, $Q_cu_leads_120K, $Q_tot_120K, (150.0/$Q_tot_120K))
Write-Output ("Updated Magnet+Cryostat Mass: Conductor={0:N0}kg + Ti-bobbins/barrel=130kg + Cryostat/MLI/Shield=160kg = {1:N0} kg" -f $total_cond_kg, ($total_cond_kg+290.0))
Write-Output ("`n>>> STAGE 2 VERIFICATION GATE STATUS: {0} <<<" -f $(if($all_ok){"ALL CHECKS PASSED"}else{"FAILED"}))
if (-not $all_ok) { exit 1 }


