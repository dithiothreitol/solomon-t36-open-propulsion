"""Master CLI runner executing all six Python physics verification gates."""

import sys

from .stage1_plasma import run_stage1
from .stage2_magnets import run_stage2
from .stage3_rf_ppu import run_stage3
from .stage4_thermal import run_stage4
from .stage5_mission import run_stage5
from .stage6_redteam import run_stage6


def main() -> int:
    gates = (
        ("Stage 1: Plasma Physics & Biot-Savart B(z)", run_stage1),
        ("Stage 2: 2D HTS REBCO Magnetics, Quench & Cryostat", run_stage2),
        ("Stage 3: RF Antennas, Faraday Shield & SiC PPU", run_stage3),
        ("Stage 4: AlN Thermomechanics & 2.5 MPa He Cooling", run_stage4),
        ("Stage 5: Ship Integration & 364-Day Mars Closure", run_stage5),
        ("Stage 6: Independent Red-Team Audit", run_stage6),
    )

    passed = 0
    failed = 0
    print("=" * 68)
    print("  SOLOMON-T36 OPEN PROPULSION - PYTHON PHYSICS VERIFICATION SUITE")
    print("=" * 68)

    for name, fn in gates:
        print(f"\n>>> Running [{name}]...")
        try:
            res = fn(verbose=True)
            if res.passed:
                print(f"[OK] PASSED: {name}")
                passed += 1
            else:
                print(f"ERROR: FAILED: {name}")
                failed += 1
        except (AssertionError, ArithmeticError, RuntimeError, ValueError) as exc:
            print(f"ERROR: FAILED: {name} ({exc})")
            failed += 1

    print("\n" + "=" * 68)
    print(f"  SUMMARY: {passed}/{len(gates)} PYTHON PHYSICS VERIFICATION GATES PASSED")
    print("=" * 68)
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
