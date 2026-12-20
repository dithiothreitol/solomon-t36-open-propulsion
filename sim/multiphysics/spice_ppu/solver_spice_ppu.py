"""WP-3 Pre-CDR Time-Domain Switching Circuit Solver for SOLOMON-T36 SiC PPU.

Simulates periodic steady-state waveforms of one active 362.5 kW PPU module (1 of 10 active + 2
hot-spare modules per 3.625 MWe SOLOMON-T36 thruster):
1. Stage A: 10 kV DC -> 800 V DC isolated resonant LLC DC-DC converter at 50 kHz.
2. Stage B: 800 V DC -> 703.8 kHz ZVS full-bridge 1700 V SiC MOSFET RF inverter (4 parallel bridges)
   with explicit dead-time Coss charge/discharge verification for true Zero-Voltage Switching (ZVS).
"""

import math
from dataclasses import dataclass

import numpy as np
from scipy.integrate import solve_ivp

PI = math.pi


@dataclass(frozen=True)
class SpicePPUResult:
    llc_f_sw_khz: float
    llc_v_out_v: float
    llc_v_ripple_pct: float
    llc_i_lr_rms_a: float
    llc_zvs_margin_ratio: float
    llc_efficiency: float
    rf_f_sw_khz: float
    rf_p_out_kw: float
    rf_i_leg_rms_a: float
    rf_v_ds_at_turnon_v: float
    rf_phase_lag_deg: float
    rf_zvs_achieved: bool
    rf_efficiency: float
    ppu_total_efficiency: float
    sic_tj_c: float
    passed: bool


def _simulate_llc_stage() -> tuple[float, float, float, float, float]:
    """Time-domain ODE simulation of 10 kV -> 800 V, 50 kHz, 362.5 kW resonant LLC DC-DC module."""
    v_in = 10000.0
    v_out_nom = 800.0
    p_mod = 362.5e3
    f_sw = 50.0e3
    t_per = 1.0 / f_sw
    omega = 2.0 * PI * f_sw

    # Full-bridge primary (4 series-stacked 3.3 kV SiC switches per leg) -> turns ratio n = 10000 / 800 = 12.5
    # At resonant operation f_sw = f_r = 50 kHz: nominal voltage gain M = 1.0 -> V_out = V_in / n = 800 V
    n_turns = 12.5
    r_load_sec = (v_out_nom**2) / p_mod             # 1.766 Ohm
    r_ac_pri = (8.0 / (PI**2)) * (n_turns**2) * r_load_sec  # ~223.6 Ohm FHA primary resistance

    # Resonant tank design: Q = 0.40 -> Z_r = Q * R_ac = 89.4 Ohm; L_m / L_r = 7.0
    z_r = 0.40 * r_ac_pri
    l_r = z_r / omega           # ~284.7 uH
    c_r = 1.0 / (omega * z_r)   # ~35.6 nF
    l_m = 7.0 * l_r             # ~1.99 mH (provides magnetizing current for primary ZVS)
    r_tank = 1.6                # Primary winding + switch conduction ESR [Ohm]
    c_out = 450.0e-6            # 800 V output filter bank [F]

    # Exact time-domain switched LLC ODE:
    # State y = [i_Lr, v_Cr, i_Lm, v_out]
    # Primary bridge square wave v_ab = +v_in (first half-cycle), -v_in (second half-cycle)
    # Rectifier clamps transformer primary voltage v_p = +n*v_out when (i_Lr - i_Lm) > 0, -n*v_out when < 0
    # Smooth diode conduction transition width i_eps = 0.25 A avoids chattering stiffness
    i_eps = 0.25

    def rhs(t: float, y: np.ndarray) -> list[float]:
        i_lr, v_cr, i_lm, v_out = y
        phase = (t % t_per) / t_per
        v_ab = v_in if phase < 0.5 else -v_in

        i_sec_ref = i_lr - i_lm
        sgn = math.tanh(i_sec_ref / i_eps)
        v_p = sgn * n_turns * v_out

        di_lr = (v_ab - v_cr - r_tank * i_lr - v_p) / l_r
        dv_cr = i_lr / c_r
        di_lm = v_p / l_m
        i_rect = abs(i_sec_ref) * n_turns
        dv_out = (i_rect - v_out / r_load_sec) / c_out
        return [di_lr, dv_cr, di_lm, dv_out]

    n_cycles = 32
    t_end = n_cycles * t_per
    t_eval = np.linspace((n_cycles - 4) * t_per, t_end, 1601)
    y0 = np.array([0.0, 0.0, -5.0, v_out_nom], dtype=np.float64)
    sol = solve_ivp(rhs, (0.0, t_end), y0, method="Radau", t_eval=t_eval, rtol=1.0e-6, atol=1.0e-8)

    i_lr_ss = sol.y[0]
    i_lm_ss = sol.y[2]
    v_out_ss = sol.y[3]

    v_out_avg = float(np.mean(v_out_ss))
    v_ripple_pct = float((np.max(v_out_ss) - np.min(v_out_ss)) / v_out_avg * 100.0)
    i_lr_rms = float(np.sqrt(np.mean(i_lr_ss**2)))

    # Peak magnetizing current at switching transition (discharges primary Coss during t_dead = 400 ns)
    i_m_peak = float(np.max(np.abs(i_lm_ss)))
    # Required ZVS current for 4-series 3.3 kV SiC leg (C_oss_eff ~ 180 pF across 10 kV in 400 ns):
    # I_zvs_min = 2 * C_oss_eff * V_in / t_dead = 2 * 180e-12 * 10000 / 400e-9 = 9.0 A
    i_zvs_min = 2.0 * 180.0e-12 * v_in / 400.0e-9
    zvs_margin = i_m_peak / i_zvs_min

    # Total module losses: tank + primary SiC conduction + core + secondary SiC Schottky rectifier
    p_out_act = float(np.mean((v_out_ss**2) / r_load_sec))
    p_tank_cond = (i_lr_rms**2) * r_tank
    # Secondary SiC Schottky diode forward drop V_f = 1.6 V at I_avg = P/800 = 453 A (2 diodes in series)
    p_rect = 2.0 * 1.6 * (p_out_act / v_out_avg)
    p_core_sw = 4200.0  # Nanocrystalline MV transformer core + residual primary ZVS turn-off loss
    eta_llc = p_out_act / (p_out_act + p_tank_cond + p_rect + p_core_sw)

    return v_out_avg, v_ripple_pct, i_lr_rms, zvs_margin, eta_llc


def _simulate_rf_zvs_inverter(v_bus: float) -> tuple[float, float, float, float, bool, float, float]:
    """Time-domain ODE of 800 V DC -> 703.8 kHz ZVS Class-DE full-bridge 1700 V SiC inverter."""
    # Single module (352 kW DC input) consists of 4 parallel 1700 V SiC full-bridge legs sharing load
    f_rf = 703.8e3
    t_per = 1.0 / f_rf
    omega = 2.0 * PI * f_rf
    t_dead = 75.0e-9  # 75 ns dead-time (5.3% of 1.421 us period)
    duty_on = 0.5 - (t_dead / t_per)  # ~0.447 per half-cycle

    # Equivalent single-leg load resistance for ~86 kW/leg (4 legs -> ~344 kW RF/module):
    # Fundamental square-wave RMS voltage V_1 = (2*sqrt(2)/pi) * V_bus * cos(pi*t_dead/T) ~ 710 V
    # For P_leg = 86 kW -> R_load_leg ~ V_1^2 / 86000 ~ 5.85 Ohm (tuned slightly inductive for ZVS!)
    r_load = 5.45
    r_esr = 0.045  # 2x 12 mOhm SiC MOSFETs in series + resonant cap/inductor ESR
    q_tank = 2.8
    # Detune slightly above series resonance (f_rf = 1.06 * f_0 -> inductive phase angle ~ +18 deg for ZVS!)
    f_res = f_rf / 1.065
    omega_0 = 2.0 * PI * f_res
    l_s = q_tank * r_load / omega_0
    c_s = 1.0 / (omega_0 * omega_0 * l_s)

    # Effective half-bridge switch node capacitance C_node = 2 * C_oss_eff (1700 V SiC MOSFET + ZVS snubber)
    # Two half-bridges in full-bridge -> differential node capacitance C_diff = C_oss_eff ~ 1.6 nF
    c_diff = 1.6e-9

    # Exact event-aligned RK4 integration over each of the 4 smooth sub-intervals per RF cycle:
    #   [0, t_on]:        S1/S4 ON  (v_br = +v_bus)
    #   [t_on, T/2]:      Dead-time 1 (v_br slews from +v_bus toward -v_bus via -i_t / c_diff, diode-clamped)
    #   [T/2, T/2+t_on]:  S2/S3 ON  (v_br = -v_bus)
    #   [T/2+t_on, T]:    Dead-time 2 (v_br slews from -v_bus toward +v_bus via -i_t / c_diff, diode-clamped)
    t_on = duty_on * t_per
    n_on_steps = 48
    n_dead_steps = 24
    r_tot = r_load + r_esr

    def rk4_step_on(i_t: float, v_c: float, v_drive: float, dt: float) -> tuple[float, float]:
        def deriv(ii: float, vc: float) -> tuple[float, float]:
            return (v_drive - vc - r_tot * ii) / l_s, ii / c_s

        k1i, k1v = deriv(i_t, v_c)
        k2i, k2v = deriv(i_t + 0.5 * dt * k1i, v_c + 0.5 * dt * k1v)
        k3i, k3v = deriv(i_t + 0.5 * dt * k2i, v_c + 0.5 * dt * k2v)
        k4i, k4v = deriv(i_t + dt * k3i, v_c + dt * k3v)
        return (
            i_t + (dt / 6.0) * (k1i + 2.0 * k2i + 2.0 * k3i + k4i),
            v_c + (dt / 6.0) * (k1v + 2.0 * k2v + 2.0 * k3v + k4v),
        )

    def rk4_step_dead(i_t: float, v_c: float, v_br: float, dt: float) -> tuple[float, float, float]:
        def deriv(ii: float, vc: float, vb: float) -> tuple[float, float, float]:
            vb_c = max(-v_bus, min(v_bus, vb))
            di = (vb_c - vc - r_tot * ii) / l_s
            dv = ii / c_s
            dvb = -ii / c_diff
            if (vb <= -v_bus and dvb < 0.0) or (vb >= v_bus and dvb > 0.0):
                dvb = 0.0
            return di, dv, dvb

        k1i, k1v, k1b = deriv(i_t, v_c, v_br)
        k2i, k2v, k2b = deriv(i_t + 0.5 * dt * k1i, v_c + 0.5 * dt * k1v, v_br + 0.5 * dt * k1b)
        k3i, k3v, k3b = deriv(i_t + 0.5 * dt * k2i, v_c + 0.5 * dt * k2v, v_br + 0.5 * dt * k2b)
        k4i, k4v, k4b = deriv(i_t + dt * k3i, v_c + dt * k3v, v_br + dt * k3b)
        v_br_new = v_br + (dt / 6.0) * (k1b + 2.0 * k2b + 2.0 * k3b + k4b)
        return (
            i_t + (dt / 6.0) * (k1i + 2.0 * k2i + 2.0 * k3i + k4i),
            v_c + (dt / 6.0) * (k1v + 2.0 * k2v + 2.0 * k3v + k4v),
            max(-v_bus, min(v_bus, v_br_new)),
        )

    n_cyc = 40
    dt_on = t_on / n_on_steps
    dt_dead = t_dead / n_dead_steps
    i_t, v_c, v_br = 0.0, 0.0, v_bus
    t_now = 0.0

    t_rec: list[float] = []
    i_rec: list[float] = []
    v_rec: list[float] = []
    v_ds_turnon = v_bus

    for cyc in range(n_cyc):
        record = cyc >= (n_cyc - 3)
        # 1. S1/S4 ON (+v_bus)
        v_br = v_bus
        for _ in range(n_on_steps):
            if record:
                t_rec.append(t_now)
                i_rec.append(i_t)
                v_rec.append(v_br)
            i_t, v_c = rk4_step_on(i_t, v_c, v_bus, dt_on)
            t_now += dt_on

        # 2. Dead-time 1 (+v_bus -> -v_bus)
        for _ in range(n_dead_steps):
            if record:
                t_rec.append(t_now)
                i_rec.append(i_t)
                v_rec.append(v_br)
            i_t, v_c, v_br = rk4_step_dead(i_t, v_c, v_br, dt_dead)
            t_now += dt_dead
        if cyc == n_cyc - 1:
            # Residual V_ds across S2/S3 just before turn-on (0 V = complete ZVS!)
            v_ds_turnon = max(v_br - (-v_bus), 0.0)

        # 3. S2/S3 ON (-v_bus)
        v_br = -v_bus
        for _ in range(n_on_steps):
            if record:
                t_rec.append(t_now)
                i_rec.append(i_t)
                v_rec.append(v_br)
            i_t, v_c = rk4_step_on(i_t, v_c, -v_bus, dt_on)
            t_now += dt_on

        # 4. Dead-time 2 (-v_bus -> +v_bus)
        for _ in range(n_dead_steps):
            if record:
                t_rec.append(t_now)
                i_rec.append(i_t)
                v_rec.append(v_br)
            i_t, v_c, v_br = rk4_step_dead(i_t, v_c, v_br, dt_dead)
            t_now += dt_dead

    t_ss = np.asarray(t_rec, dtype=np.float64)
    i_ss = np.asarray(i_rec, dtype=np.float64)
    v_br_ss = np.asarray(v_rec, dtype=np.float64)
    zvs_ok = v_ds_turnon < 40.0  # < 5% of 800 V bus = true ZVS!

    # Fundamental phase lag of i_ss behind v_br_ss (trapezoidal Fourier integral on non-uniform dt)
    t_span = float(t_ss[-1] - t_ss[0])
    c_cos = np.cos(omega * t_ss)
    c_sin = np.sin(omega * t_ss)
    v_phasor = (np.trapezoid(v_br_ss * c_cos, t_ss) - 1.0j * np.trapezoid(v_br_ss * c_sin, t_ss)) / t_span
    i_phasor = (np.trapezoid(i_ss * c_cos, t_ss) - 1.0j * np.trapezoid(i_ss * c_sin, t_ss)) / t_span
    phase_lag_deg = math.degrees(np.angle(v_phasor / i_phasor))

    i_leg_rms = float(math.sqrt(np.trapezoid(i_ss**2, t_ss) / t_span))
    p_rf_leg = (i_leg_rms**2) * r_load
    p_rf_mod = 4.0 * p_rf_leg

    # Loss audit per 4-bridge module (16x 1700 V SiC MOSFETs):
    p_cond_mod = 4.0 * (i_leg_rms**2) * (2.0 * 0.012)  # 2 switches conducting in series per bridge
    # Zero turn-on loss under ZVS + residual turn-off E_off = 0.30 mJ/switch (matching Stage 3)
    p_sw_turnon_res = 16.0 * 0.5 * 0.8e-9 * (v_ds_turnon**2) * f_rf
    p_sw_turnoff = 16.0 * 0.30e-3 * f_rf
    p_mag_drv = 5500.0
    p_loss_mod = p_cond_mod + p_sw_turnon_res + p_sw_turnoff + p_mag_drv
    eta_rf = p_rf_mod / (p_rf_mod + p_loss_mod)

    # Junction temperature audit on 85 C (358 K) cold plate (R_th_j_cp = 0.12 K/W)
    p_dev = (p_cond_mod + p_sw_turnon_res + p_sw_turnoff) / 16.0
    tj_c = 85.0 + p_dev * 0.12

    return p_rf_mod / 1000.0, i_leg_rms, v_ds_turnon, phase_lag_deg, zvs_ok, eta_rf, tj_c


def run_spice_ppu(verbose: bool = True) -> SpicePPUResult:
    """Execute WP-3 time-domain switching verification of the LLC + 704 kHz ZVS SiC PPU."""
    v_out, v_rip, i_lr_rms, zvs_m_llc, eta_llc = _simulate_llc_stage()
    p_rf_kw, i_leg_rms, v_ds_on, phi_deg, zvs_rf, eta_rf, tj_c = _simulate_rf_zvs_inverter(v_out)
    eta_tot = eta_llc * eta_rf

    passed = (
        (abs(v_out - 800.0) <= 25.0)
        and (v_rip < 2.0)
        and (zvs_m_llc >= 1.5)
        and zvs_rf
        and (phi_deg > 8.0)
        and (eta_tot >= 0.920)
        and (tj_c <= 150.0)
    )

    if verbose:
        print("=== PRE-CDR WP-3: TIME-DOMAIN SPICE SWITCHING SOLVER (SiC PPU MODULE) ===")
        print(
            f"Stage A (10kV->800V LLC @ 50kHz): V_out={v_out:.1f}V (ripple={v_rip:.2f}%) | "
            f"I_Lr_rms={i_lr_rms:.1f}A | ZVS margin={zvs_m_llc:.2f}x | eta_LLC={eta_llc*100:.2f}%"
        )
        print(
            f"Stage B (800V->703.8kHz ZVS SiC): P_RF={p_rf_kw:.1f}kW/mod (10x={p_rf_kw*10/1000:.2f}MW) | "
            f"I_leg={i_leg_rms:.1f}A | V_ds(turn-on)={v_ds_on:.1f}V (ZVS={zvs_rf}, phi=+{phi_deg:.1f}deg) | "
            f"eta_RF={eta_rf*100:.2f}%"
        )
        print(
            f"Combined PPU: eta_tot={eta_tot*100:.2f}% (Stage 1 req >=92.0%) | "
            f"SiC MOSFET Tj={tj_c:.1f}C (limit 150C, rated 175C)"
        )
        status = "PASSED" if passed else "FAILED"
        print(f">>> WP-3 SPICE PPU STATUS: {status} <<<")

    return SpicePPUResult(
        llc_f_sw_khz=50.0,
        llc_v_out_v=v_out,
        llc_v_ripple_pct=v_rip,
        llc_i_lr_rms_a=i_lr_rms,
        llc_zvs_margin_ratio=zvs_m_llc,
        llc_efficiency=eta_llc,
        rf_f_sw_khz=703.8,
        rf_p_out_kw=p_rf_kw,
        rf_i_leg_rms_a=i_leg_rms,
        rf_v_ds_at_turnon_v=v_ds_on,
        rf_phase_lag_deg=phi_deg,
        rf_zvs_achieved=zvs_rf,
        rf_efficiency=eta_rf,
        ppu_total_efficiency=eta_tot,
        sic_tj_c=tj_c,
        passed=passed,
    )


if __name__ == "__main__":
    res = run_spice_ppu(verbose=True)
    raise SystemExit(0 if res.passed else 1)
