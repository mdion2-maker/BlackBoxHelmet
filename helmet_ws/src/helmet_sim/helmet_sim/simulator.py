"""Top-level simulation: scenario -> ground truth -> sensors -> labels. Pure Python, no ROS.

    from helmet_sim.simulator import simulate
    res = simulate("single_high_hit", seed=3)
    res.sensors["accel"], res.truth_out["q"], res.labels
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from impact_detection import metrics as M
from impact_detection.severity import classify

from .engine import Truth, simulate_truth
from .geometry import az_el_from_unit
from .scenario import load_scenario, resolve_scenario
from .sensor_models import SensorConfig, SensorSuite

G = 9.80665


@dataclass
class SimResult:
    scenario: dict           # fully resolved scenario (reproducible)
    truth: Truth             # internal-rate truth
    truth_out: dict          # truth sampled at the output timestamps
    sensors: dict            # t, accel, gyro, high_g, mag_t, mag, fsr, layout, sensor_meta
    labels: list             # one dict per impact / glitch


def _labels(scn: dict, truth: Truth, glitches: list) -> list:
    floor = float(scn.get("label_floor_g", 10.0))
    t = truth.t
    a_mag = np.linalg.norm(truth.a_b, axis=1) / G
    out = []
    for pl in truth.impacts:
        t0, T, Tr = pl["t0"], pl["T"], pl["Tr"]
        lin = (t >= t0 - 0.002) & (t <= t0 + T + 0.002)
        rot = (t >= t0 - 0.002) & (t <= t0 + max(T, Tr) + 0.01)
        tl, al = t[lin], a_mag[lin]
        if tl.size < 2:
            continue
        hr = M.hic(tl, al)
        gm = (tl >= t0) & (tl <= t0 + T)
        bric_v, w_pk = M.bric_from_series(truth.w_b[rot])
        peak_g = float(al.max())
        peak_w = float(np.linalg.norm(truth.w_b[rot], axis=1).max())
        peak_alpha = float(np.linalg.norm(truth.alpha_b[rot], axis=1).max())
        sev = classify(hr.hic, bric_v, peak_g, peak_alpha)
        kind = pl["kind"]
        head = kind == "head_impact" and pl["worn"]
        i_pk = np.flatnonzero(lin)[int(np.argmax(al))]
        d = truth.a_b[i_pk] / (np.linalg.norm(truth.a_b[i_pk]) or 1.0)
        az, el = az_el_from_unit(pl["location"])
        out.append(dict(
            id=len(out), kind=kind, worn=bool(pl["worn"]), frame=pl["frame"], contact=pl["contact"],
            should_detect=bool(head and peak_g >= floor),
            dont_care=bool(head and 0.8 * floor <= peak_g < floor),
            t_onset=float(t0), t_peak=float(t[i_pk]), duration_s=float(T),
            peak_linear_accel_g=peak_g, peak_angular_velocity=peak_w, peak_angular_accel=peak_alpha,
            hic15=hr.hic, gsi=M.gsi(tl[gm], al[gm]), bric=bric_v, omega_peaks=w_pk.tolist(),
            severity=sev.level, severity_label=sev.label,
            direction=d.tolist(), location=list(map(float, pl["location"])),
            azimuth_deg=az, elevation_deg=el, contact_force_n=float(pl["force_n"]),
            contact_normal_force_n=float(pl["force_normal_n"]),
            contact_tangential_force_n=float(pl["force_tangential_n"]),
            delta_v_mps=float(pl["delta_v"]),
        ))
    for gl in glitches:
        out.append(dict(
            id=len(out), kind="glitch", worn=bool(scn.get("worn", True)), frame="sensor", contact=False,
            should_detect=False, dont_care=False, t_onset=float(gl["t_s"]), t_peak=float(gl["t_s"]),
            duration_s=float(gl.get("samples", 1)) / float(scn.get("sample_rate_hz", 1000.0)),
            peak_linear_accel_g=0.0, peak_angular_velocity=0.0, peak_angular_accel=0.0, hic15=0.0,
            gsi=0.0, bric=0.0, omega_peaks=[0, 0, 0], severity=0, severity_label="none",
            direction=[0, 0, 0], location=[0, 0, 0], azimuth_deg=0.0, elevation_deg=0.0,
            contact_force_n=0.0, contact_normal_force_n=0.0, contact_tangential_force_n=0.0, delta_v_mps=0.0,
        ))
    return out


def simulate(scenario="single_high_hit", seed: int = 0, overrides: dict | None = None,
             resolved: dict | None = None) -> SimResult:
    """Run one scenario. `scenario` is a name, a YAML path or an already-loaded spec dict."""
    if resolved is None:
        spec = scenario if isinstance(scenario, dict) else load_scenario(scenario)
        resolved = resolve_scenario(spec, seed, overrides)
    scn = resolved
    truth = simulate_truth(scn)
    os_ = int(scn.get("oversample", 4))
    rng = np.random.default_rng(int(scn.get("seed", 0)) + 104729)
    suite = SensorSuite(SensorConfig.from_dict(scn.get("sensors")), rng)
    glitches = list(scn.get("sensor_glitches") or [])
    sensors = suite.measure(truth, os_, glitches)
    idx = np.arange(os_ - 1, truth.t.size, os_)
    truth_out = dict(
        t=truth.t[idx], q=truth.q[idx], p=truth.p[idx], v=truth.v[idx], a_w=truth.a_w[idx],
        a_b=truth.a_b[idx], w_b=truth.w_b[idx], alpha_b=truth.alpha_b[idx], worn=truth.worn[idx],
        phase=truth.phase[idx], impact_id=truth.impact_id[idx], phase_names=truth.phase_names,
        gyro_bias=sensors.get("gyro_bias_true"),
    )
    return SimResult(scn, truth, truth_out, sensors, _labels(scn, truth, glitches))
