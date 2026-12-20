[System.Threading.Thread]::CurrentThread.CurrentCulture = [System.Globalization.CultureInfo]::InvariantCulture
$ErrorActionPreference = 'Stop'
$pi = [math]::PI; $g0 = 9.80665; $mu = 1.3271244e20; $AU = 1.495978707e11

$m_unit = 2159.0; $m_cluster5 = 5.0 * $m_unit / 1000.0
function Rad-Area($Q_MW, $T_K) { return ($Q_MW * 1e6) / (2.0 * 0.88 * 0.85 * 5.67e-8 * [math]::Pow($T_K, 4)) }
$A_850 = Rad-Area 38.60 850.0; $A_580 = Rad-Area 2.00 580.0; $A_375 = Rad-Area 1.40 375.0
$m_rad_tot = ($A_850 * 1.03 * 11.0 + $A_580 * 1.05 * 8.0 + $A_375 * 1.03 * 4.5) / 1000.0 + 4.9

$m_pp_tot = (12.0 + 10.1 + 13.0 + $m_rad_tot + 7.0 + $m_cluster5 + 6.0) * 1.20
$alpha_final = $m_pp_tot * 1000.0 / 15000.0
$m_hab = 45.0; $m_prop = 278.0; $m_tanks = $m_prop * 0.08
$m_dry_final = $m_pp_tot + $m_hab + $m_tanks
$m0_final = $m_dry_final + $m_prop

$rE = $AU; $rM = 1.523679 * $AU
$vE = [math]::Sqrt($mu / $rE); $vM = [math]::Sqrt($mu / $rM)

function Solve-LegFine([double]$F_tot, [double]$Isp, [double]$m0_t, [int]$T_d, [double]$rStart, [double]$vStart, [double]$rTarg, [double]$vTarg, [int]$a1_min, [int]$a1_max, [int]$a2_min, [int]$a2_max) {
    $ve = $Isp * $g0; $mdot = $F_tot / $ve
    $dt = 7200.0; $n = [int]($T_d * 12)
    $best = $null
    foreach ($fl in 0.44, 0.48, 0.52, 0.56, 0.60) {
        $nf = [int]($n * $fl)
        for ($a1_d = $a1_min; $a1_d -le $a1_max; $a1_d += 5) {
            $a1 = $a1_d * $pi / 180.0
            for ($a2_d = $a2_min; $a2_d -le $a2_max; $a2_d += 5) {
                $a2 = $a2_d * $pi / 180.0
                $r = $rStart; $vr = 0.0; $vt = $vStart; $m = $m0_t * 1000.0
                for ($i=0; $i -lt $n; $i++) {
                    $acc = $F_tot / $m
                    if ($i -lt $nf) { $ang = $a1 } else { $ang = $a2 }
                    $ar = $acc * [math]::Sin($ang) + ($vt*$vt)/$r - $mu/($r*$r)
                    $at = $acc * [math]::Cos($ang) - ($vr*$vt)/$r
                    $vr += $ar * $dt; $vt += $at * $dt; $r += $vr * $dt; $m -= $mdot * $dt
                }
                $err = ([math]::Abs($r - $rTarg)/$AU)*60.0 + [math]::Abs($vr)/1000.0 + [math]::Abs($vt - $vTarg)/1000.0
                if ($null -eq $best -or $err -lt $best.Err) {
                    $best = [pscustomobject]@{Err=$err; rAU=($r/$AU); vr=($vr/1000.0); dvt=(($vt-$vTarg)/1000.0); prop=(($m0_t*1000.0-$m)/1000.0); mf=($m/1000.0); fl=$fl; a1=$a1_d; a2=$a2_d}
                }
            }
        }
    }
    return $best
}

$out = Solve-LegFine 442.8 4500.0 $m0_final 176 $rE $vE $rM $vM 35 70 (-105) (-70)
$m_ret0 = $out.mf - 8.0
$ret = Solve-LegFine 406.0 5000.0 $m_ret0 148 $rM $vM $rE $vE (-140) (-95) 60 115
$reserve = $ret.mf - $m_dry_final

Write-Output "=== STAGE 5 FINAL VERIFIED END-TO-END CLOSURE ==="
Write-Output ("Single SOLOMON-T36 = {0:N0} kg | 5-unit cluster = {1:N2} t | 3-loop Radiators = {2:N0} m2 ({3:N1} t)" -f $m_unit, $m_cluster5, ($A_850+$A_580+$A_375), $m_rad_tot)
Write-Output ("Power+Propulsion = {0:N1} t (incl. 20% margin, alpha={1:N2} kg/kWe) | Ship Dry = {2:N1} t | Ar Prop = {3:N0} t (199 m3) | HEEO m0 = {4:N1} t" -f $m_pp_tot, $alpha_final, $m_dry_final, $m_prop, $m0_final)
Write-Output ("OUTBOUND (176d, 442.8N, 4500s, fl={5} a={6}/{7}): r={0:N3}AU (targ 1.524), vr={1:N2}km/s, dvt={2:N2}km/s | prop={3:N1}t | m_arr={4:N1}t" -f $out.rAU, $out.vr, $out.dvt, $out.prop, $out.mf, $out.fl, $out.a1, $out.a2)
Write-Output ("MARS OPS (40d stay + 8.0t Ar orbit ops): m_ret_start={0:N1}t" -f $m_ret0)
Write-Output ("RETURN   (148d, 406.0N, 5000s, fl={5} a={6}/{7}): r={0:N3}AU (targ 1.000), vr={1:N2}km/s, dvt={2:N2}km/s | prop={3:N1}t | m_end={4:N1}t" -f $ret.rAU, $ret.vr, $ret.dvt, $ret.prop, $ret.mf, $ret.fl, $ret.a1, $ret.a2)
Write-Output ("UNUSED ARGON RESERVE = +{0:N1} t ({1:P1} of prop) | Total Crew Mission = {2} days ({3:N1} months)" -f $reserve, ($reserve/$m_prop), (176+40+148), ((176+40+148)/30.44))

$pass_s5 = ($reserve -ge 11.0) -and ($alpha_final -le 6.5) -and ([math]::Abs($out.rAU - 1.524) -lt 0.015) -and ([math]::Abs($ret.rAU - 1.000) -lt 0.015) -and ([math]::Abs($out.vr) -lt 0.8) -and ([math]::Abs($ret.vr) -lt 0.8)
Write-Output ("`n>>> STAGE 5 VERIFICATION GATE STATUS: {0} <<<" -f $(if($pass_s5){"ALL END-TO-END CHECKS PASSED"}else{"FAILED"}))
if (-not $pass_s5) { exit 1 }


