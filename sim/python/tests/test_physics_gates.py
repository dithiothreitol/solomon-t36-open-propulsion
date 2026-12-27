"""Pytest suite verifying all six physics gates and parity with the locked baseline."""

import csv
import json
import math
import sys
from pathlib import Path

import pytest
from solomon_sim import (
    run_mars_windows,
    run_p54_mission_sensitivity,
    run_p54_verification,
    run_repo_audit,
    run_stage1,
    run_stage2,
    run_stage3,
    run_stage4,
    run_stage5,
    run_stage6,
)

REPO_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT / "cad"))
sys.path.insert(0, str(REPO_ROOT / "cad" / "t200"))
sys.path.insert(0, str(REPO_ROOT / "sim" / "future_v2"))
sys.path.insert(0, str(REPO_ROOT / "sim" / "multiphysics"))
sys.path.insert(0, str(REPO_ROOT / "sim" / "testbed"))
sys.path.insert(0, str(REPO_ROOT / "sim" / "validation"))
sys.path.insert(0, str(REPO_ROOT / "sim" / "trl_flight_200kw"))
from benchmark_vx200_hdlt import run_vv_literature_benchmark  # noqa: E402
from cht_he_aln.solver_aln_neutron_degradation import run_aln_neutron_audit  # noqa: E402
from cht_he_aln.solver_cht_he_aln import run_cht_he_aln  # noqa: E402
from diagnostics.lab_diagnostics_pipeline import run_lab_diagnostics_verification  # noqa: E402
from em_icrh_faraday.solver_aln_erosion import run_aln_erosion_audit  # noqa: E402
from em_icrh_faraday.solver_em_icrh import run_em_icrh_faraday  # noqa: E402
from em_icrh_faraday.solver_icrh_stix import run_icrh_stix_2d  # noqa: E402
from lab_electronics_spice import run_lab_electronics_verification  # noqa: E402
from plasma_nozzle.solver_mhd_detachment import run_mhd_detachment_2d  # noqa: E402
from quench_buckling.solver_quench_buckling import run_quench_and_buckling  # noqa: E402
from solver_lab_3kw import run_lab_3kw_verification  # noqa: E402
from solver_solomon_ii_fusion import run_solomon_ii_study  # noqa: E402
from solver_t200_buildable import run_t200_buildable_design  # noqa: E402
from solver_t200_structural import run_t200_structural_design  # noqa: E402
from spice_ppu.solver_spice_ppu import run_spice_ppu  # noqa: E402
from testbed.verify_lab_cad import check_lab_interferences, verify_lab_cad_envelope  # noqa: E402
from verify_cad_geometry import check_interferences, verify_cad_envelope  # noqa: E402
from verify_t200_cad import check_t200_interferences, verify_t200_cad_envelope  # noqa: E402


def test_stage1_plasma_and_bfield():
    res = run_stage1(verbose=False)
    assert res.passed
    assert res.monotonic_after_choke
    assert res.b_peak_choke_t == pytest.approx(3.531, abs=0.002)
    assert res.mirror_ratio == pytest.approx(1.99, abs=0.02)
    assert res.gap_backplate_mm == pytest.approx(17.8, abs=0.2)

    cruise = res.modes[1]
    assert cruise.isp_s == 4500.0
    assert cruise.eta_jet == pytest.approx(0.674, abs=0.002)
    assert cruise.thrust_single_n == pytest.approx(110.7, abs=0.2)
    assert cruise.mdot_single_gs == pytest.approx(2.51, abs=0.02)
    assert cruise.clearance_3rl_mm == pytest.approx(18.6, abs=0.2)
    assert cruise.detachment_radius_m == pytest.approx(1.16, abs=0.02)


def test_stage2_magnets_quench_and_cryostat():
    res = run_stage2(verbose=False)
    assert res.passed
    assert abs(res.sum_fz_kn) < 1.0e-6
    assert res.total_conductor_kg == pytest.approx(333.4, abs=0.5)
    assert res.bz_choke_t == pytest.approx(3.629, abs=0.005)
    assert res.bz_icrh_t == pytest.approx(1.831, abs=0.005)
    assert res.mirror_ratio == pytest.approx(1.98, abs=0.01)
    assert res.quench_v_gnd_v == pytest.approx(750.0, abs=0.1)
    assert res.quench_tau_s == pytest.approx(1.232, abs=0.005)
    assert res.quench_margin == pytest.approx(1.65, abs=0.02)
    assert res.q_load_40k_w == pytest.approx(7.51, abs=0.05)
    assert res.q_load_120k_w == pytest.approx(87.6, abs=0.2)
    assert res.magnet_cryo_mass_kg == pytest.approx(623.4, abs=0.5)


def test_stage3_rf_antennas_and_sic_ppu():
    res = run_stage3(verbose=False)
    assert res.passed
    assert res.f_icrh_mhz == pytest.approx(0.704, abs=0.001)
    assert res.eta_hel == pytest.approx(0.943, abs=0.002)
    assert res.eta_icrh == pytest.approx(0.930, abs=0.002)
    assert res.v_icrh_peak_kv == pytest.approx(4.89, abs=0.05)
    assert res.eta_ppu_tot == pytest.approx(0.9433, abs=0.001)
    assert res.p_loss_ppu_kw == pytest.approx(205.4, abs=1.0)
    assert res.sic_tj_c == pytest.approx(121.1, abs=0.2)


def test_stage4_thermal_aln_and_helium_cooling():
    res = run_stage4(verbose=False)
    assert res.passed
    assert res.delta_nak_icrh_mm == pytest.approx(0.42, abs=0.01)
    assert res.dt_aln_peak_k == pytest.approx(11.5, abs=0.1)
    assert res.sigma_th_aln_mpa == pytest.approx(10.9, abs=0.1)
    assert res.sf_aln == pytest.approx(29.3, abs=0.2)
    assert res.t_aln_inner_max_k == pytest.approx(712.0, abs=1.0)
    assert res.p_pump_total_kwe == pytest.approx(12.0, abs=0.2)
    assert res.t_w_backplate_max_k == pytest.approx(663.0, abs=1.0)
    assert res.swirl_orifice_d_mm == pytest.approx(1.37, abs=0.02)


def test_stage5_ship_integration_and_mars_closure():
    res = run_stage5(verbose=False)
    assert res.passed
    assert res.rad_area_total_m2 == pytest.approx(1915.0, abs=3.0)
    assert res.m_radiators_t == pytest.approx(20.4, abs=0.2)
    assert res.alpha_kg_kwe == pytest.approx(6.34, abs=0.02)
    assert res.m_dry_t == pytest.approx(162.4, abs=0.2)
    assert res.m0_heeo_t == pytest.approx(440.4, abs=0.2)
    assert res.outbound.prop_t == pytest.approx(152.6, abs=0.3)
    assert res.inbound.prop_t == pytest.approx(105.9, abs=0.3)
    assert res.reserve_argon_t == pytest.approx(11.5, abs=0.2)
    assert res.total_mission_days == 364
    # Verify high-order DOP853 agrees closely with 2-hour Euler baseline
    assert abs(res.outbound.rk8_r_au - res.outbound.r_au) < 0.015
    assert abs(res.inbound.rk8_r_au - res.inbound.r_au) < 0.015


def test_stage6_redteam_independent_audit():
    res = run_stage6(verbose=False)
    assert res.passed
    assert res.l_series_total_h == pytest.approx(3.08, abs=0.02)
    assert res.e_mag_exact_mj == pytest.approx(0.55, abs=0.02)
    assert res.m23_h == pytest.approx(0.10, abs=0.01)
    assert res.bore_eddy_ti_kw == pytest.approx(2.77, abs=0.05)
    assert res.bore_eddy_ag_cu_kw == pytest.approx(0.30, abs=0.02)
    assert res.ion_skin_depth_mm == pytest.approx(75.6, abs=0.2)
    assert res.di_over_rp == pytest.approx(1.16, abs=0.01)
    assert res.t_rad_pbn_inner_k == pytest.approx(1942.0, abs=3.0)
    assert res.t_rad_aln_inner_k == pytest.approx(1631.0, abs=3.0)
    assert res.hemo_argon_t == pytest.approx(4.0, abs=0.1)
    assert res.lmo_argon_t == pytest.approx(40.7, abs=0.2)
    assert math.isfinite(res.alfven_speed_kms)


def test_cad_envelope_and_zero_interferences():
    assert check_interferences() == []
    assert verify_cad_envelope()
    exports_dir = REPO_ROOT / "cad" / "exports"
    for fname in (
        "solomon_t36_assembly.step",
        "solomon_t36_cutaway.step",
        "solomon_t36_full.stl",
        "solomon_t36_cutaway.stl",
    ):
        fpath = exports_dir / fname
        assert fpath.exists() and fpath.stat().st_size > 100_000


def test_solomon_p54_reactor_and_brayton():
    res = run_p54_verification(verbose=False)
    assert res.passed
    assert res.baseline_p54a.p_electric_net_mw == pytest.approx(15.14, abs=0.05)
    assert res.baseline_p54a.eta_net == pytest.approx(0.282, abs=0.002)
    assert res.baseline_p54a.t_rad_mean_eff_k == pytest.approx(852.0, abs=2.0)
    assert res.baseline_p54a.rad_area_m2 == pytest.approx(859.0, abs=5.0)
    assert res.hm_burnup_5fpy_pct == pytest.approx(3.03, abs=0.05)
    assert res.shield_dose_hab_sv_yr < 0.025
    assert res.p54_subsystem_mass_t == pytest.approx(42.1, abs=0.1)


def test_mars_3d_jpl_windows_2033_2039():
    sols = run_mars_windows(verbose=False)
    assert len(sols) == 6
    assert all(s.closed for s in sols)
    conj = [s for s in sols if s.mission_class == "conjunction"]
    opp = [s for s in sols if s.mission_class == "opposition_40d"]
    assert [s.year for s in conj] == [2033, 2035, 2037, 2039]
    assert [s.year for s in opp] == [2033, 2035]
    for s in conj:
        assert s.out_pos_err_km < 15.0
        assert s.ret_pos_err_km < 15.0
        assert s.reserve_argon_t > 15.0
    for s in opp:
        assert s.stay_days == 40
        assert s.reserve_argon_t > 5.0


def test_precdr_wp3_em_faraday():
    res = run_em_icrh_faraday(verbose=False)
    assert res.passed
    assert res.mag_transmission_slotted >= 0.95
    assert res.mag_transmission_solid <= 0.05
    assert res.capacitive_suppression_pct >= 85.0
    assert res.warm_bore_eddy_loss_kw < 1.0


def test_precdr_wp2_quench_and_buckling():
    res = run_quench_and_buckling(verbose=False)
    assert res.passed
    assert res.t_hot_nominal_pde_k < 100.0
    assert 90.0 < res.t_hot_wide_zone_pde_k < 135.0
    assert res.t_hot_2d_turn_to_turn_k < 130.0
    assert res.t_hot_worst_fault_k < 150.0
    assert res.barrel_yield_sf > 35.0
    assert res.buckling_sf_nasa > 60.0


def test_precdr_wp4_cht_he_aln():
    res = run_cht_he_aln(verbose=False)
    assert res.passed
    assert res.t_he_out_k == pytest.approx(640.0, abs=1.0)
    assert res.t_aln_plasma_max_k < 750.0
    assert res.effective_fin_factor >= 1.65
    assert res.sf_aln_flex >= 20.0
    assert res.energy_balance_err_pct < 0.1


def test_precdr_wp3_spice_ppu():
    res = run_spice_ppu(verbose=False)
    assert res.passed
    assert res.llc_v_out_v == pytest.approx(793.2, abs=10.0)
    assert res.rf_zvs_achieved
    assert res.rf_v_ds_at_turnon_v < 5.0
    assert res.ppu_total_efficiency >= 0.94
    assert res.sic_tj_c <= 130.0


def test_v1_lab_3kw_testbed():
    res = run_lab_3kw_verification(verbose=False)
    assert res.passed
    assert res.monotonic_after_choke
    assert res.mirror_ratio == pytest.approx(1.95, abs=0.05)
    assert res.helicon_l_ant_mm == pytest.approx(120.0, abs=5.0)
    assert res.thrust_mn == pytest.approx(36.0, abs=1.0)
    assert res.chamber_p_bg_pa < 0.05
    assert res.cex_mfp_m >= 0.25


def test_v1_lab_cad_and_exports():
    assert check_lab_interferences() == []
    assert verify_lab_cad_envelope()
    exports_dir = REPO_ROOT / "cad" / "testbed" / "exports"
    for fname in (
        "solomon_lab_3kw_full.step",
        "solomon_lab_3kw_cutaway.step",
        "solomon_lab_3kw_full.stl",
        "solomon_lab_3kw_cutaway.stl",
    ):
        fpath = exports_dir / fname
        assert fpath.exists() and fpath.stat().st_size > 100_000


def test_v1_cdr_drawings_and_bom():
    assets_dir = REPO_ROOT / "docs" / "assets"
    for png in (
        "cdr_sheet1_solomon_t36_envelope.png",
        "cdr_sheet2_lab_3kw_testbed.png",
    ):
        fpath = assets_dir / png
        assert fpath.exists() and fpath.stat().st_size > 50_000

    bom_path = REPO_ROOT / "docs" / "testbed" / "BOM_SOLOMON_LAB_3KW.csv"
    assert bom_path.exists()
    with bom_path.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 13
    total_usd = sum(float(r["Est_Total_USD"]) for r in rows)
    assert total_usd == pytest.approx(21450.0, abs=1.0)


def test_v2_solomon_ii_fusion_upgrade_study():
    res = run_solomon_ii_study(verbose=False)
    assert res.passed
    assert res.q_eng_fission_parity_rad == pytest.approx(1.38, abs=0.05)
    assert len(res.shield_cases) == 4
    # Separating pulsed D-3He FRC from aft T36 cuts shield mass by > 45 t vs in-bore HTS
    assert res.shield_cases[1].shield_mass_t < 22.0
    assert res.shield_cases[2].shield_mass_t > 60.0
    assert res.shield_cases[3].shield_mass_t > 150.0
    # DOP853 Mars round-trip closure across baseline + Tier 2A (15 MWe) + Tier 2B (30 MWe)
    base, tier2a, tier2b = res.tiers
    assert base.total_days == 364
    assert tier2a.total_days == 342
    assert tier2b.total_days == 288
    assert tier2a.alpha_sys_kg_kwe < base.alpha_sys_kg_kwe
    assert tier2b.alpha_sys_kg_kwe < tier2a.alpha_sys_kg_kwe
    assert tier2a.reserve_argon_t > 10.0
    assert tier2b.reserve_argon_t > 10.0


def test_v2_solomon_ii_chart_and_docs():
    chart = REPO_ROOT / "docs" / "assets" / "solomon_ii_v2_trade_study.png"
    assert chart.exists() and chart.stat().st_size > 50_000
    assert (REPO_ROOT / "docs" / "en" / "STUDY_SOLOMON_II_V2_EN.md").exists()
    assert (REPO_ROOT / "docs" / "pl" / "STUDY_SOLOMON_II_V2_PL.md").exists()


def test_repo_links_style_and_licenses():
    res = run_repo_audit(repo_root=REPO_ROOT, verbose=False)
    assert res.links_checked >= 80
    assert res.broken_links == ()
    assert res.style_issues == ()
    assert res.license_issues == ()
    assert res.ps1_ascii_issues == ()
    assert res.passed


def test_v11_aln_25kh_rf_sputtering_erosion():
    res = run_aln_erosion_audit(verbose=False)
    assert res.passed
    assert res.recession_25kh_unshielded_mm > 2.0
    assert res.recession_25kh_shielded_mm < 0.15
    assert res.wall_retained_pct_shielded >= 97.0


def test_v11_p54b_conservative_1450k_mars_sensitivity():
    res = run_p54_mission_sensitivity(verbose=False)
    assert res.passed
    assert res.baseline_p54a.total_days == 364
    assert res.p54b_fixed_trip.closed
    assert res.p54b_fixed_trip.total_days <= 390
    assert res.p54b_fixed_trip.reserve_argon_t >= 10.0
    assert res.delta_rad_area_m2 > 1400.0


def test_v11_external_solver_decks_completeness():
    openems_src = (REPO_ROOT / "sim" / "multiphysics" / "em_icrh_faraday" / "openems_icrh_faraday.py").read_text(
        encoding="utf-8"
    )
    assert "AddLumpedPort" in openems_src
    qb_dir = REPO_ROOT / "sim" / "multiphysics" / "quench_buckling"
    assert (qb_dir / "ti64_barrel.geo").exists()
    assert (qb_dir / "elmer_quench_transient.sif").exists()
    of_dir = REPO_ROOT / "sim" / "multiphysics" / "cht_he_aln" / "openfoam_case"
    for rel in (
        "Allrun",
        "system/controlDict",
        "system/blockMeshDict",
        "system/fvSchemes",
        "system/fvSolution",
        "constant/regionProperties",
        "constant/helium_channel/thermophysicalProperties",
        "constant/helium_channel/turbulenceProperties",
        "constant/aln_liner/thermophysicalProperties",
        "constant/si3n4_shroud/thermophysicalProperties",
        "0/helium_channel/T",
        "0/helium_channel/U",
        "0/helium_channel/p_rgh",
        "0/aln_liner/T",
        "0/si3n4_shroud/T",
    ):
        assert (of_dir / rel).exists(), f"Missing OpenFOAM file: {rel}"


def test_v12_2d_magnetic_nozzle_detachment():
    res = run_mhd_detachment_2d(verbose=False)
    assert res.passed
    assert res.turnback_fraction == 0.0
    assert res.alfven_mach_exit > 2.5
    assert res.detachment_inward_deg > 5.0
    assert res.eta_divergence_2d >= 0.90
    assert res.effective_isp_s >= 4400.0


def test_v12_2d_stix_icrh_magnetic_beach():
    res = run_icrh_stix_2d(verbose=False)
    assert res.passed
    assert res.r_plasma_stix_ohm >= 2.5
    assert res.mode_selectivity >= 12.0
    assert res.core_power_fraction_pct >= 70.0
    assert res.eta_icrh_stix_pct >= 92.0
    assert res.poynting_err_pct < 5.0


def test_v12_lab_13p56mhz_class_de_and_lmatch():
    res = run_lab_electronics_verification(verbose=False)
    assert res.passed
    assert res.class_de_zvs
    assert res.class_de_v_ds_turnon_v < 5.0
    assert res.class_de_efficiency_pct >= 95.0
    assert all(p.within_bom_limits and p.vswr < 1.01 for p in res.points)
    assert (REPO_ROOT / "sim" / "testbed" / "lab_13p56mhz_class_de.cir").exists()


def test_v12_lab_diagnostics_sop_and_chart():
    res, *_ = run_lab_diagnostics_verification(verbose=False)
    assert res.passed
    assert res.langmuir.te_err_pct < 3.0
    assert res.langmuir.r2_fit > 0.99
    assert res.bdot.max_beta >= 0.30
    assert res.thrust.thrust_mn == pytest.approx(36.0, abs=1.5)
    assert (REPO_ROOT / "docs" / "testbed" / "SOP_SOLOMON_LAB_3KW.md").exists()
    chart = REPO_ROOT / "docs" / "assets" / "solomon_v12_plasma_and_lab.png"
    assert chart.exists() and chart.stat().st_size > 50_000


def test_v13_vx200_and_helicon_literature_vv():
    res = run_vv_literature_benchmark(verbose=False)
    assert res.passed
    assert 63.0 <= res.vx200_high_isp_eta_pred_pct <= 81.0
    assert 93.0 <= res.nozzle_eta_2d_pct <= 96.0
    assert 6.0 <= res.lab_3kw_eta_pct <= 20.0
    assert 10.0 <= res.lab_3kw_tp_mn_kw <= 25.0


def test_v13_aln_neutron_degradation_and_fidelity_docs():
    res = run_aln_neutron_audit(verbose=False)
    assert res.passed
    assert res.ppu_vault_case.sic_ppu_safe
    assert not res.unshielded_10m_case.sic_ppu_safe
    assert res.deep_saturation_case.aln_safe
    assert res.deep_saturation_case.sf_aln >= 4.0
    assert res.deep_saturation_case.t_aln_inner_k < 850.0
    assert (REPO_ROOT / "docs" / "en" / "MODEL_FIDELITY_AND_VALIDATION_EN.md").exists()
    assert (REPO_ROOT / "docs" / "pl" / "MODEL_FIDELITY_AND_VALIDATION_PL.md").exists()
    chart = REPO_ROOT / "docs" / "assets" / "solomon_v13_vv_and_radiation.png"
    assert chart.exists() and chart.stat().st_size > 50_000


def test_v14_solomon_t200_trl_buildable_design():
    res = run_t200_buildable_design(verbose=False)
    assert res.passed
    assert res.magnet.monotonic_after_choke
    assert res.magnet.b_choke_t >= 2.80
    assert res.magnet.cryocooler_margin_50k >= 2.0
    assert res.sic_seb_derating_pct <= 40.0
    assert res.thermal.sf_aln_sat_eol >= 20.0
    assert all(m.passed for m in res.modes)
    assert res.mission_sep_cislunar.passed
    assert res.mission_nep_mars_cargo.passed
    assert (REPO_ROOT / "docs" / "en" / "SOLOMON_T200_TRL_DESIGN_EN.md").exists()
    assert (REPO_ROOT / "docs" / "pl" / "SOLOMON_T200_TRL_DESIGN_PL.md").exists()
    chart = REPO_ROOT / "docs" / "assets" / "solomon_t200_buildable_design.png"
    assert chart.exists() and chart.stat().st_size > 50_000


def test_v15_external_decks_and_notebook_integrity():
    openems_src = (
        REPO_ROOT / "sim" / "multiphysics" / "em_icrh_faraday" / "openems_icrh_faraday.py"
    ).read_text(encoding="utf-8")
    assert '["PMC", "PML_8", "PBC", "PBC", "PML_8", "PML_8"]' in openems_src
    assert "ICRH_PhaseA_AgCu" in openems_src
    assert "ICRH_PhaseB_AgCu" in openems_src

    of_dir = REPO_ROOT / "sim" / "multiphysics" / "cht_he_aln" / "openfoam_case"
    for rel in (
        "0/helium_channel/k",
        "0/helium_channel/omega",
        "0/helium_channel/nut",
        "0/helium_channel/alphat",
        "0/helium_channel/p",
        "system/fvSchemes.solid",
        "system/fvSolution.solid",
    ):
        assert (of_dir / rel).exists(), f"Missing hardened OpenFOAM file: {rel}"
    for rel in ("system/blockMeshDict", "0/aln_liner/T", "0/si3n4_shroud/T"):
        assert "front_back_insulated" in (of_dir / rel).read_text(encoding="utf-8")

    qb_dir = REPO_ROOT / "sim" / "multiphysics" / "quench_buckling"
    assert "Stability Analysis = Logical True" in (qb_dir / "elmer_quench_buckling.sif").read_text(
        encoding="utf-8"
    )
    assert (qb_dir / "rebco_turn.geo").exists()

    lab_cir = (REPO_ROOT / "sim" / "testbed" / "lab_13p56mhz_class_de.cir").read_text(
        encoding="utf-8"
    )
    assert "NBAL=1.5811" in lab_cir
    llc_cir = (
        REPO_ROOT / "sim" / "multiphysics" / "spice_ppu" / "llc_10kv_800v_50khz.cir"
    ).read_text(encoding="utf-8")
    assert "VBUS bus_p" not in llc_cir

    nb_path = REPO_ROOT / "sim" / "python" / "notebooks" / "solomon_t36_verification.ipynb"
    nb_data = json.loads(nb_path.read_text(encoding="utf-8"))
    assert nb_data["nbformat"] == 4 and len(nb_data["cells"]) >= 6
    nb_text = json.dumps(nb_data)
    assert "v1.5" in nb_text and "run_t200_structural_design" in nb_text


def test_v15_solomon_t200_structural_and_bom():
    res = run_t200_structural_design(verbose=False)
    assert res.passed
    assert res.total_mass_kg == pytest.approx(300.0, abs=0.1)
    assert res.com_offset_mm < 5.0
    assert res.gimbal_min_sf_yield > 20.0
    assert res.cryostat_launch_buckling_sf > 100.0
    assert res.cryostat_1bar_collapse_sf > 5.0
    assert res.g10_euler_buckling_sf > 5.0
    assert res.g10_freq_lateral_hz > 60.0
    assert res.g10_heat_leak_45k_w < 0.35
    assert res.barrel_buckling_sf_nasa > 100.0
    assert res.tie_rod_cold_sf_yield > 2.5
    assert res.flange_seal_clamp_margin > 1.35
    assert res.jacket_proof_sf > 15.0

    bom_path = REPO_ROOT / "docs" / "t200" / "BOM_SOLOMON_T200_EM.csv"
    assert bom_path.exists()
    with bom_path.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 22
    total_mass = sum(float(r["Total_Mass_kg"]) for r in rows)
    assert total_mass == pytest.approx(300.0, abs=0.1)


def test_v15_solomon_t200_cad_exports_and_blueprints():
    assert check_t200_interferences() == []
    assert verify_t200_cad_envelope()

    exports_dir = REPO_ROOT / "cad" / "t200" / "exports"
    for fname in (
        "solomon_t200_em_full.step",
        "solomon_t200_em_cutaway.step",
        "solomon_t200_em_full.stl",
        "solomon_t200_em_cutaway.stl",
    ):
        fpath = exports_dir / fname
        assert fpath.exists() and fpath.stat().st_size > 500_000

    viewer = REPO_ROOT / "cad" / "t200" / "viewer_t200_3d.html"
    assert viewer.exists() and viewer.stat().st_size > 200_000

    assets_dir = REPO_ROOT / "docs" / "assets"
    for png in (
        "solomon_t200_em_3d_cutaway.png",
        "t200_sheet1_assembly_cross_section.png",
        "t200_sheet2_structural_details.png",
    ):
        fpath = assets_dir / png
        assert fpath.exists() and fpath.stat().st_size > 80_000

    assert (REPO_ROOT / "cad" / "t200" / "README.md").exists()
    assert (REPO_ROOT / "docs" / "en" / "SOLOMON_T200_STRUCTURAL_DESIGN_EN.md").exists()
    assert (REPO_ROOT / "docs" / "pl" / "SOLOMON_T200_STRUCTURAL_DESIGN_PL.md").exists()
