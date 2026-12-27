"""Master CLI runner executing the SOLOMON-T36 Python physics verification gates.

Usage:
    solomon-verify          # Run the 6 locked baseline physics gates (Stages 1 to 6)
    solomon-verify --all    # Run all baseline, P54, 3D Mars, Pre-CDR, CAD, 3 kW lab, and v2.0 gates
"""

from __future__ import annotations

import argparse
import sys
from collections.abc import Callable
from typing import Any

from .mars_windows import run_mars_windows
from .p54_mission_sensitivity import run_p54_mission_sensitivity
from .p54_reactor_brayton import run_p54_verification
from .stage1_plasma import run_stage1
from .stage2_magnets import run_stage2
from .stage3_rf_ppu import run_stage3
from .stage4_thermal import run_stage4
from .stage5_mission import run_stage5
from .stage6_redteam import run_stage6


def _run_extended_gates() -> list[tuple[str, Callable[[], bool]]]:
    """Load extended Pre-CDR, CAD, 3 kW benchtop, v2.0, and repo-audit checks."""
    from .repo_audit import find_repo_root, run_repo_audit

    repo_root = find_repo_root()
    for sub in (
        repo_root / "cad",
        repo_root / "cad" / "t200",
        repo_root / "sim" / "multiphysics",
        repo_root / "sim" / "testbed",
        repo_root / "sim" / "future_v2",
        repo_root / "sim" / "validation",
        repo_root / "sim" / "trl_flight_200kw",
    ):
        s_sub = str(sub)
        if s_sub not in sys.path:
            sys.path.insert(0, s_sub)

    from benchmark_vx200_hdlt import run_vv_literature_benchmark
    from cht_he_aln.solver_aln_neutron_degradation import run_aln_neutron_audit
    from cht_he_aln.solver_cht_he_aln import run_cht_he_aln
    from diagnostics.lab_diagnostics_pipeline import run_lab_diagnostics_verification
    from em_icrh_faraday.solver_aln_erosion import run_aln_erosion_audit
    from em_icrh_faraday.solver_em_icrh import run_em_icrh_faraday
    from em_icrh_faraday.solver_icrh_stix import run_icrh_stix_2d
    from lab_electronics_spice import run_lab_electronics_verification
    from plasma_nozzle.solver_mhd_detachment import run_mhd_detachment_2d
    from quench_buckling.solver_quench_buckling import run_quench_and_buckling
    from solver_lab_3kw import run_lab_3kw_verification
    from solver_solomon_ii_fusion import run_solomon_ii_study
    from solver_t200_buildable import run_t200_buildable_design
    from solver_t200_structural import run_t200_structural_design
    from spice_ppu.solver_spice_ppu import run_spice_ppu
    from testbed.verify_lab_cad import verify_lab_cad_envelope
    from verify_cad_geometry import verify_cad_envelope
    from verify_t200_cad import verify_t200_cad_envelope

    return [
        ("CAD Flight Envelope (26 parts)", verify_cad_envelope),
        ("SOLOMON-P54 Reactor & Brayton PDR", lambda: run_p54_verification(verbose=False).passed),
        ("SOLOMON-P54B 1450 K Mars Sensitivity", lambda: run_p54_mission_sensitivity(verbose=False).passed),
        ("Mars 3D JPL Windows 2033-2039", lambda: all(s.closed for s in run_mars_windows(verbose=False))),
        ("Pre-CDR WP-3 EM Faraday Shield", lambda: run_em_icrh_faraday(verbose=False).passed),
        ("v1.1 AlN 25,000-Hour RF Erosion", lambda: run_aln_erosion_audit(verbose=False).passed),
        ("v1.2 2D Stix Plasma ICRH Beach", lambda: run_icrh_stix_2d(verbose=False).passed),
        ("v1.2 2D Magnetic Nozzle Detachment", lambda: run_mhd_detachment_2d(verbose=False).passed),
        ("Pre-CDR WP-2 NIST Quench (1D/2D) & Buckling", lambda: run_quench_and_buckling(verbose=False).passed),
        ("Pre-CDR WP-4 2D/3D CHT He/AlN", lambda: run_cht_he_aln(verbose=False).passed),
        ("Pre-CDR WP-3 SPICE LLC & SiC ZVS PPU", lambda: run_spice_ppu(verbose=False).passed),
        ("v1.0 SOLOMON-T36-LAB 3 kW Testbed", lambda: run_lab_3kw_verification(verbose=False).passed),
        ("v1.2 Lab 13.56 MHz Class-DE & L-Match", lambda: run_lab_electronics_verification(verbose=False).passed),
        ("v1.2 Lab Diagnostics Reduction Pipeline", lambda: run_lab_diagnostics_verification(verbose=False)[0].passed),
        ("v1.0 Benchtop CAD Envelope (10 parts)", verify_lab_cad_envelope),
        ("v1.3 VX-200 & Helicon Literature V&V", lambda: run_vv_literature_benchmark(verbose=False).passed),
        ("v1.3 NEP 25,000-Hour AlN Neutron Audit", lambda: run_aln_neutron_audit(verbose=False).passed),
        ("v1.4 SOLOMON-T200-EM 200 kWe TRL Design", lambda: run_t200_buildable_design(verbose=False).passed),
        ("v1.5 SOLOMON-T200-EM Structural Mechanics", lambda: run_t200_structural_design(verbose=False).passed),
        ("v1.5 SOLOMON-T200-EM CAD Envelope (39 zones)", verify_t200_cad_envelope),
        ("v2.0 SOLOMON-II Conditional Fusion Study", lambda: run_solomon_ii_study(verbose=False).passed),
        ("Repo Integrity (Links, Style, Licenses)", lambda: run_repo_audit(repo_root=repo_root, verbose=False).passed),
    ]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="SOLOMON-T36 Automated Physics Verification Runner")
    parser.add_argument(
        "--all",
        action="store_true",
        help="Run extended Pre-CDR, CAD, P54, 3D Mars, 3 kW lab, v2.0, and repo-audit gates in addition to Stages 1-6",
    )
    parser.add_argument(
        "--quiet",
        action="store_true",
        help="Suppress detailed per-stage physics tables and print gate pass/fail summary only",
    )
    args = parser.parse_args(argv)
    verbose = not args.quiet

    core_gates: tuple[tuple[str, Callable[..., Any]], ...] = (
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

    for name, fn in core_gates:
        print(f"\n>>> Running [{name}]...")
        try:
            res = fn(verbose=verbose)
            if res.passed:
                print(f"[OK] PASSED: {name}")
                passed += 1
            else:
                print(f"ERROR: FAILED: {name}")
                failed += 1
        except (AssertionError, ArithmeticError, RuntimeError, ValueError) as exc:
            print(f"ERROR: FAILED: {name} ({exc})")
            failed += 1

    total = len(core_gates)
    if args.all:
        ext_gates = _run_extended_gates()
        total += len(ext_gates)
        for name, check_fn in ext_gates:
            print(f"\n>>> Running [{name}]...")
            try:
                if check_fn():
                    print(f"[OK] PASSED: {name}")
                    passed += 1
                else:
                    print(f"ERROR: FAILED: {name}")
                    failed += 1
            except (AssertionError, ArithmeticError, RuntimeError, ValueError, OSError) as exc:
                print(f"ERROR: FAILED: {name} ({exc})")
                failed += 1

    print("\n" + "=" * 68)
    print(f"  SUMMARY: {passed}/{total} PYTHON PHYSICS VERIFICATION GATES PASSED")
    print("=" * 68)
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
