"""v1.2 University Testbed RF Electronics Solver: 3.0 kW 13.56 MHz SiC Class-DE Driver & L-Match.

Verifies the RF power delivery chain for SOLOMON-T36-LAB (1 to 5 kW, 3.0 kW nominal):
1. Exact complex L-match impedance synthesis matching the 120 mm Nagoya-III Helicon antenna
   (L_ant = 0.48 uH, R_load = 2.5 to 6.5 Ohm across 1 to 5 kW argon plasma modes) to a 50 Ohm
   coaxial line using the BOM vacuum variable capacitors (2x 15-500 pF, 15 kV, 80 A RMS) plus
   one 470 pF fixed high-voltage shunt padding capacitor.
2. Capacitor peak voltage (< 15 kV) and RMS current (< 80 A) safety margins across 1 to 5 kW.
3. Time-domain event-aligned RK4 simulation of the 400 V DC -> 13.56 MHz SiC Class-DE full-bridge
   inverter confirming ZVS turn-on and >= 94% RF conversion efficiency.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

PI = math.pi


@dataclass(frozen=True)
class LMatchPoint:
    p_rf_kw: float
    r_load_ohm: float
    c_shunt_tot_pf: float
    c_shunt_var_pf: float
    c_series_var_pf: float
    vswr: float
    i_ant_rms_a: float
    v_cap_series_peak_kv: float
    v_ant_peak_kv: float
    within_bom_limits: bool


@dataclass(frozen=True)
class LabElectronicsResult:
    f_rf_mhz: float
    l_ant_uh: float
    pad_shunt_pf: float
    points: tuple[LMatchPoint, ...]
    nominal_3kw: LMatchPoint
    class_de_p_out_kw: float
    class_de_v_ds_turnon_v: float
    class_de_efficiency_pct: float
    class_de_zvs: bool
    passed: bool


def solve_l_match_point(
    p_rf_w: float,
    r_load_ohm: float,
    l_ant_h: float = 0.48e-6,
    f_hz: float = 13.56e6,
    z0_ohm: float = 50.0,
    c_pad_shunt_pf: float = 470.0,
) -> LMatchPoint:
    """Compute exact L-match shunt/series capacitors, VSWR, currents, and peak voltages."""
    omega = 2.0 * PI * f_hz
    x_ant = omega * l_ant_h
    q_match = math.sqrt((z0_ohm / r_load_ohm) - 1.0)

    # Shunt cap across 50 Ohm input transforms 50 Ohm down to R_load in series with +j*Q*R_load
    x_c_shunt = z0_ohm / q_match
    c_shunt_tot = 1.0 / (omega * x_c_shunt)
    c_shunt_tot_pf = c_shunt_tot * 1.0e12
    c_shunt_var_pf = c_shunt_tot_pf - c_pad_shunt_pf

    # Series cap cancels remaining inductive reactance (X_ant - Q*R_load)
    x_c_series = x_ant - q_match * r_load_ohm
    c_series_var = 1.0 / (omega * x_c_series)
    c_series_var_pf = c_series_var * 1.0e12

    # Independent complex ABCD / impedance check -> verify exact Z_in == 50 + j0 Ohm
    z_branch = complex(r_load_ohm, x_ant - 1.0 / (omega * c_series_var))
    y_in = (1.0 / z_branch) + 1j * omega * c_shunt_tot
    z_in = 1.0 / y_in
    gamma = abs((z_in - z0_ohm) / (z_in + z0_ohm))
    vswr = (1.0 + gamma) / max(1.0 - gamma, 1.0e-12)

    # Currents and voltages at full power P_rf
    i_ant_rms = math.sqrt(p_rf_w / r_load_ohm)
    v_cap_series_peak = math.sqrt(2.0) * i_ant_rms * x_c_series
    v_ant_peak = math.sqrt(2.0) * i_ant_rms * math.hypot(r_load_ohm, x_ant)

    within_bom = (
        (15.0 <= c_shunt_var_pf <= 500.0)
        and (15.0 <= c_series_var_pf <= 500.0)
        and (vswr < 1.05)
        and (i_ant_rms <= 80.0)
        and (v_cap_series_peak <= 15000.0)
        and (v_ant_peak <= 15000.0)
    )

    return LMatchPoint(
        p_rf_kw=p_rf_w / 1000.0,
        r_load_ohm=r_load_ohm,
        c_shunt_tot_pf=c_shunt_tot_pf,
        c_shunt_var_pf=c_shunt_var_pf,
        c_series_var_pf=c_series_var_pf,
        vswr=vswr,
        i_ant_rms_a=i_ant_rms,
        v_cap_series_peak_kv=v_cap_series_peak / 1000.0,
        v_ant_peak_kv=v_ant_peak / 1000.0,
        within_bom_limits=within_bom,
    )


def simulate_class_de_13p56mhz() -> tuple[float, float, float, bool, np.ndarray, np.ndarray, np.ndarray]:
    """Event-aligned RK4 simulation of 400 V DC -> 13.56 MHz, 3.0 kW SiC Class-DE full-bridge.

    State y = [i_tank, v_c_tank, v_ab] across 4 smooth switching sub-intervals per RF period:
      [0, t_on]: S1+S4 ON (v_ab = +V_dc)
      [t_on, T/2]: dead-time (C_diff commutated by lagging inductive tank current -> ZVS!)
      [T/2, T/2+t_on]: S2+S3 ON (v_ab = -V_dc)
      [T/2+t_on, T]: dead-time (C_diff commutated back to +V_dc -> ZVS!)
    """
    f_rf = 13.56e6
    t_per = 1.0 / f_rf
    omega = 2.0 * PI * f_rf
    v_dc = 400.0
    t_on = 0.36 * t_per  # 36% Class-DE duty cycle (14% dead-time = 10.3 ns for clean ZVS at 13.56 MHz)
    t_dead = 0.5 * t_per - t_on

    # Series resonant tank tuned inductively (f_rf = 1.13 * f_0) into matched load R_eq = 22.5 Ohm
    # (via 1:1.49 RF impedance transformer to 50 Ohm coax) delivering ~3.0 kW at 400 V DC.
    # Realistic 650 V / 1200 V SiC MOSFET effective Coss at 400 V: C_diff = 85 pF.
    r_eq = 20.0
    r_esr = 0.35
    r_on_pair = 0.050  # 2x 25 mOhm SiC MOSFETs in series
    c_diff = 85.0e-12  # Effective differential Coss + ZVS shunt capacitance [F]
    f_0 = f_rf / 1.13
    q_tank = 4.2
    l_tank = q_tank * r_eq / (2.0 * PI * f_0)
    c_tank = 1.0 / (((2.0 * PI * f_0) ** 2) * l_tank)

    def rk4_step(y: np.ndarray, dt: float, state: str) -> np.ndarray:
        def deriv(yy: np.ndarray) -> np.ndarray:
            it, vc, vab = yy
            if state == "pos":
                v_sw = v_dc - r_on_pair * it
                di = (v_sw - vc - (r_eq + r_esr) * it) / l_tank
                dvc = it / c_tank
                return np.array([di, dvc, 0.0])
            if state == "neg":
                v_sw = -v_dc - r_on_pair * it
                di = (v_sw - vc - (r_eq + r_esr) * it) / l_tank
                dvc = it / c_tank
                return np.array([di, dvc, 0.0])
            # Dead-time: body diodes clamp v_ab cleanly to [-v_dc, +v_dc]
            v_clamped = max(-v_dc, min(v_dc, vab))
            di = (v_clamped - vc - (r_eq + r_esr) * it) / l_tank
            dvc = it / c_tank
            dvab = (
                0.0
                if (vab >= v_dc and (-it) > 0.0) or (vab <= -v_dc and (-it) < 0.0)
                else -it / c_diff
            )
            return np.array([di, dvc, dvab])

        k1 = deriv(y)
        k2 = deriv(y + 0.5 * dt * k1)
        k3 = deriv(y + 0.5 * dt * k2)
        k4 = deriv(y + dt * k3)
        yn = y + (dt / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
        if state == "pos":
            yn[2] = v_dc
        elif state == "neg":
            yn[2] = -v_dc
        else:
            yn[2] = max(-v_dc, min(v_dc, yn[2]))
        return yn

    y = np.array([0.0, 0.0, v_dc], dtype=np.float64)
    n_cyc = 55
    n_on = 40
    n_dead = 24
    dt_on = t_on / n_on
    dt_dead = t_dead / n_dead

    t_last: list[float] = []
    i_last: list[float] = []
    v_last: list[float] = []
    v_ds_turnon = 400.0
    p_cond_sum = 0.0
    p_load_sum = 0.0
    n_samples_last = 0

    for cyc in range(n_cyc):
        t_cur = 0.0
        for state, n_st, dt_s in (
            ("pos", n_on, dt_on),
            ("dead1", n_dead, dt_dead),
            ("neg", n_on, dt_on),
            ("dead2", n_dead, dt_dead),
        ):
            if cyc == n_cyc - 1 and state == "pos":
                # Measure residual V_ds across S1+S4 right before turn-on
                v_ds_turnon = max(0.0, v_dc - y[2])
            if state == "pos":
                y[2] = v_dc
            elif state == "neg":
                y[2] = -v_dc
            for _ in range(n_st):
                y = rk4_step(y, dt_s, state)
                t_cur += dt_s
                if cyc == n_cyc - 1:
                    t_last.append(t_cur * 1.0e9)
                    i_last.append(float(y[0]))
                    v_last.append(float(y[2]))
                    p_load_sum += (float(y[0]) ** 2) * r_eq * dt_s
                    p_cond_sum += (float(y[0]) ** 2) * (r_esr + (r_on_pair if state in ("pos", "neg") else 0.0)) * dt_s
                    n_samples_last += 1

    p_out_w = p_load_sum / t_per
    p_cond_w = p_cond_sum / t_per
    p_gate_core_w = 55.0  # Gate drive + RF balun core losses at 13.56 MHz
    p_sw_resid_w = 2.0 * (0.5 * c_diff * (v_ds_turnon**2)) * f_rf
    eta_pct = (p_out_w / (p_out_w + p_cond_w + p_gate_core_w + p_sw_resid_w)) * 100.0
    zvs_ok = v_ds_turnon < 10.0
    _ = omega, n_samples_last
    return (
        p_out_w / 1000.0,
        v_ds_turnon,
        eta_pct,
        zvs_ok,
        np.asarray(t_last, dtype=np.float64),
        np.asarray(i_last, dtype=np.float64),
        np.asarray(v_last, dtype=np.float64),
    )


def run_lab_electronics_verification(verbose: bool = True) -> LabElectronicsResult:
    """Verify 1 to 5 kW L-match tuning range and 3.0 kW 13.56 MHz SiC Class-DE driver."""
    # Plasma loading resistance increases with density across 1 kW -> 3 kW -> 5 kW Helicon sweep
    pts = (
        solve_l_match_point(1000.0, 3.20),
        solve_l_match_point(3000.0, 4.62),
        solve_l_match_point(5000.0, 5.80),
    )
    nom = pts[1]
    p_out_kw, v_turnon, eta_pct, zvs_ok, *_ = simulate_class_de_13p56mhz()

    passed = (
        all(p.within_bom_limits for p in pts)
        and zvs_ok
        and (2.7 <= p_out_kw <= 3.4)
        and (eta_pct >= 94.0)
    )

    if verbose:
        print("=== v1.2 SOLOMON-T36-LAB: 13.56 MHz SiC CLASS-DE RF DRIVER & L-MATCH ===")
        for p in pts:
            print(
                f"  P_RF={p.p_rf_kw:3.1f} kW (R_L={p.r_load_ohm:.2f} Ohm): "
                f"C_sh_var={p.c_shunt_var_pf:5.1f} pF (+470 pad), C_ser_var={p.c_series_var_pf:5.1f} pF | "
                f"VSWR={p.vswr:.3f} | I_ant={p.i_ant_rms_a:4.1f} A (<80A) | "
                f"V_cap={p.v_cap_series_peak_kv:.2f} kV, V_ant={p.v_ant_peak_kv:.2f} kV (<15kV) | OK={p.within_bom_limits}"
            )
        print(
            f"13.56 MHz SiC Class-DE (400 V DC): P_out = {p_out_kw:.2f} kW | "
            f"V_ds(turn-on) = {v_turnon:.1f} V (ZVS={zvs_ok}) | eta = {eta_pct:.2f}% (>=94%)"
        )
        print(f">>> LAB 13.56 MHz RF ELECTRONICS STATUS: {'PASSED' if passed else 'FAILED'} <<<")

    return LabElectronicsResult(
        f_rf_mhz=13.56,
        l_ant_uh=0.48,
        pad_shunt_pf=470.0,
        points=pts,
        nominal_3kw=nom,
        class_de_p_out_kw=p_out_kw,
        class_de_v_ds_turnon_v=v_turnon,
        class_de_efficiency_pct=eta_pct,
        class_de_zvs=zvs_ok,
        passed=passed,
    )


if __name__ == "__main__":
    out = run_lab_electronics_verification(verbose=True)
    raise SystemExit(0 if out.passed else 1)
