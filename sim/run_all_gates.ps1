# SOLOMON-T36 Open Propulsion - Master Physics Verification Runner
# Runs all 6 independent numerical verification gates (cross-platform: PowerShell 5.1 & pwsh 7+)
$ErrorActionPreference = 'Stop'
[System.Threading.Thread]::CurrentThread.CurrentCulture = [System.Globalization.CultureInfo]::InvariantCulture

$dir = Split-Path -Parent $MyInvocation.MyCommand.Path
$gates = @(
    @{ Name = "Stage 1: Plasma Physics & Biot-Savart B(z)"; File = "stage1_plasma_bfield.ps1" },
    @{ Name = "Stage 2: 2D HTS REBCO Magnetics, Quench & Cryostat"; File = "stage2_magnets_cryo.ps1" },
    @{ Name = "Stage 3: RF Antennas, Faraday Shield & SiC PPU"; File = "stage3_rf_ppu.ps1" },
    @{ Name = "Stage 4: AlN Thermomechanics & 2.5 MPa He Cooling"; File = "stage4_thermal_aln.ps1" },
    @{ Name = "Stage 5: Ship Integration & 364-Day Mars Closure"; File = "stage5_integration_crossaudit.ps1" },
    @{ Name = "Stage 6: Independent Red-Team Audit"; File = "redteam_independent_audit.ps1" }
)

$passed = 0
$failed = 0
Write-Output "=================================================================="
Write-Output "  SOLOMON-T36 OPEN PROPULSION - AUTOMATED PHYSICS VERIFICATION"
Write-Output "=================================================================="

foreach ($g in $gates) {
    Write-Output "`n>>> Running [$($g.Name)]..."
    $path = Join-Path $dir $g.File
    $global:LASTEXITCODE = 0
    try {
        & $path
        if ($LASTEXITCODE -and $LASTEXITCODE -ne 0) {
            Write-Output "ERROR: FAILED: $($g.Name) (exit code $LASTEXITCODE)"
            $failed++
        } else {
            Write-Output "[OK] PASSED: $($g.Name)"
            $passed++
        }
    } catch {
        Write-Output "ERROR: FAILED: $($g.Name) ($_)"
        $failed++
    }
}

Write-Output "`n=================================================================="
Write-Output ("  SUMMARY: {0}/{1} PHYSICS VERIFICATION GATES PASSED" -f $passed, $gates.Count)
Write-Output "=================================================================="
if ($failed -gt 0) { exit 1 }
exit 0

