#!/usr/bin/env python3
"""Offline evaluation of the head-motion dead reckoning against simulator ground truth.

For every scenario and seed it runs, sample by sample and exactly as the live system does:
simulator -> Mack's EKF (with the sim set-down calibration, as ekf.launch.py does) -> Adhi's
detector -> head_motion() on each accepted final event, then compares with ground truth.

    python3 src/helmet_dead_reckoning/tools/evaluate_dead_reckoning.py --seeds 20 --out results_mike

Pure Python: no ROS or colcon build needed (run from helmet_ws/).
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

SRC = Path(__file__).resolve().parents[2]
for pkg in ("helmet_sim", "impact_detection", "helmet_ekf", "helmet_dead_reckoning"):
    if str(SRC / pkg) not in sys.path:
        sys.path.insert(0, str(SRC / pkg))

from helmet_dead_reckoning.motion import DrConfig, head_motion, quat_angle_deg, quat_to_R  # noqa: E402

G = 9.80665

SCENARIOS = ["motorcycle_crash", "fall_from_height_worn", "single_high_hit", "single_low_hit",
             "oblique_hit", "repeated_hits", "offroad_ride"]


def _yaw(q):
    R = quat_to_R(np.asarray(q, float)[None])[0]
    return math.atan2(R[1, 0], R[0, 0])


def run_ekf(s):
    """Mack's EKF over the run, as ekf_node does with sim_calibration:=true (seed 0)."""
    from helmet_ekf.calibration import setdown_calibration, simulate_setdown
    from helmet_ekf.ekf import EkfParams, EkfRunner
    meta = s["sensor_meta"]
    g0 = np.array(meta.get("gyro", {}).get("initial_bias_rad_s", [0.0, 0.0, 0.0]), float)
    acc_A, acc_B, gyr, _ = simulate_setdown(meta, g0, np.random.default_rng(0))
    ba, bg = setdown_calibration(acc_A, acc_B, gyr)
    r = EkfRunner(EkfParams(accel_bias=ba, gyro_bias0=bg, gyro_bias0_std=1e-3))
    tq, qs, n = [], [], 0
    for ti, w, a in zip(s["t"], s["gyro"], s["accel"]):
        r.step(float(ti), w, a)
        if r.initialized:
            n += 1
            if n % 10 == 0:                     # published at 100 Hz
                tq.append(float(ti))
                qs.append(r.q.copy())
    return np.array(tq), np.array(qs)


def one(job):
    scn, seed = job
    from helmet_sim.simulator import simulate
    from impact_detection.offline import run_on_sim
    res = simulate(scn, seed=seed)
    s, tr = res.sensors, res.truth_out
    finals, _, _ = run_on_sim(res)
    tq, q = run_ekf(s)
    # "perfect sensors": the true specific force and orientation, no clipping. The gap between this
    # and the truth is the simulator itself (e.g. on landing it zeroes the rebound velocity without
    # an acceleration, and on the ground it clamps v_z), which a real IMU would see.
    f_true = tr["a_b"] + np.einsum("nji,j->ni", quat_to_R(tr["q"]), np.array([0.0, 0.0, G]))
    ideal_cfg = DrConfig(accel_range_g=1e9)
    rows = []
    for ev in finals:
        if ev.get("rejected"):
            continue
        m = head_motion(ev, s["t"], s["accel"], s["gyro"], tq, q, s.get("high_g"))
        mi = head_motion(ev, tr["t"], f_true, tr["w_b"], tr["t"], tr["q"], None, ideal_cfg)
        if m is None or mi is None:
            continue
        t0, t1 = m["window_s"]
        tt = tr["t"]
        i0, i1 = int(np.searchsorted(tt, t0)), min(int(np.searchsorted(tt, t1)), len(tt) - 1)
        i_s = int(np.searchsorted(tt, t0 - 0.02))
        # EKF world yaw is the start heading: rotate our result into the truth frame
        j0 = int(np.clip(np.searchsorted(tq, t0), 0, len(tq) - 1))
        d = _yaw(tr["q"][i0]) - _yaw(q[j0])
        Rz = np.array([[math.cos(d), -math.sin(d), 0], [math.sin(d), math.cos(d), 0], [0, 0, 1]])
        disp = m["displacement_m"] if m["displacement_m"] is not None else m["displacement_relative_to_pre_impact_m"]
        est = Rz @ np.array(disp)
        true = tr["p"][i1] - tr["p"][i0]
        if m["velocity_reference"] == "relative_to_pre_impact":   # relative to the pre-impact motion
            true = true - tr["v"][i_s] * (tt[i1] - tt[i0])
        w = tr["w_b"][i0:i1 + 1]
        total_true = math.degrees(float(np.sum(np.linalg.norm(w, axis=1)) * np.mean(np.diff(tt))))
        row = dict(
            scenario=scn, seed=seed, event_id=m["event_id"], mode=m["velocity_reference"],
            window_s=t1 - t0, high_g_samples=m["high_g_samples"],
            disp_est=est.tolist(), disp_true=true.tolist(),
            disp_err_m=float(np.linalg.norm(est - true)), disp_true_m=float(np.linalg.norm(true)),
            vert_err_m=float(est[2] - true[2]),
            disp_ideal=mi["displacement_m"] or mi["displacement_relative_to_pre_impact_m"],
            disp_err_vs_ideal_m=float(np.linalg.norm(est - np.array(mi["displacement_m"] or mi["displacement_relative_to_pre_impact_m"]))),
            ideal_mode=mi["velocity_reference"],
            net_rot_est=m["net_rotation_deg"], net_rot_true=quat_angle_deg(tr["q"][i0], tr["q"][i1]),
            total_rot_est=m["total_rotation_deg"], total_rot_true=total_true,
        )
        if "impact_speed_mps" in m:
            row["impact_speed_est"] = m["impact_speed_mps"]
            row["impact_speed_true"] = float(np.linalg.norm(tr["v"][i_s]))
            if "impact_speed_mps" in mi:
                row["impact_speed_ideal"] = mi["impact_speed_mps"]
        rows.append(row)
    return rows


def _med(x):
    return float(np.median(x)) if len(x) else float("nan")


def summarize(rows):
    out = {"events": len(rows), "per_scenario": {}}
    for name in ["all"] + SCENARIOS:
        r = [x for x in rows if name == "all" or x["scenario"] == name]
        if not r:
            continue
        sp = [x for x in r if "impact_speed_est" in x]
        out["per_scenario"][name] = dict(
            events=len(r),
            still_at_end=sum(x["mode"] == "still_at_end" for x in r),
            disp_err_median_m=_med([x["disp_err_m"] for x in r]),
            disp_err_p90_m=float(np.percentile([x["disp_err_m"] for x in r], 90)),
            disp_err_vs_ideal_median_m=_med([x["disp_err_vs_ideal_m"] for x in r]),
            impact_speed_err_vs_ideal_median_pct=_med([abs(x["impact_speed_est"] - x["impact_speed_ideal"]) / max(x["impact_speed_ideal"], 0.1) * 100 for x in sp if "impact_speed_ideal" in x and x["impact_speed_ideal"] > 1.0]),
            impact_speed_err_vs_ideal_median_mps=_med([abs(x["impact_speed_est"] - x["impact_speed_ideal"]) for x in sp if "impact_speed_ideal" in x]),
            disp_true_median_m=_med([x["disp_true_m"] for x in r]),
            net_rot_err_median_deg=_med([abs(x["net_rot_est"] - x["net_rot_true"]) for x in r]),
            total_rot_err_median_pct=_med([abs(x["total_rot_est"] - x["total_rot_true"]) / max(x["total_rot_true"], 1e-6) * 100 for x in r]),
            impact_speed_err_median_mps=_med([abs(x["impact_speed_est"] - x["impact_speed_true"]) for x in sp]),
            impact_speed_err_median_pct=_med([abs(x["impact_speed_est"] - x["impact_speed_true"]) / max(x["impact_speed_true"], 0.1) * 100 for x in sp if x["impact_speed_true"] > 1.0]),
            impact_speed_true_median_mps=_med([x["impact_speed_true"] for x in sp]),
        )
    return out


def plots(rows, out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    sp = [x for x in rows if "impact_speed_est" in x]
    fig, ax = plt.subplots(1, 2, figsize=(12, 4.8))
    cols = {s: c for s, c in zip(SCENARIOS, plt.cm.tab10.colors)}
    for s in SCENARIOS:
        r = [x for x in sp if x["scenario"] == s]
        if r:
            ax[0].scatter([x["impact_speed_true"] for x in r], [x["impact_speed_est"] for x in r],
                          s=18, color=cols[s], label=s.replace("_", " "))
    m = max([x["impact_speed_true"] for x in sp] + [1])
    ax[0].plot([0, m], [0, m], "k--", lw=1)
    ax[0].set_xlabel("true head speed at impact (m/s)")
    ax[0].set_ylabel("dead-reckoned (m/s)")
    ax[0].set_title("Head speed at impact")
    ax[0].legend(fontsize=8)
    data = [[x["disp_err_m"] for x in rows if x["scenario"] == s] for s in SCENARIOS]
    keep = [i for i, d in enumerate(data) if d]
    ax[1].boxplot([data[i] for i in keep], showfliers=True)
    ax[1].set_xticks(range(1, len(keep) + 1))
    ax[1].set_xticklabels([SCENARIOS[i].replace("_", "\n") for i in keep], fontsize=8)
    ax[1].set_ylabel("displacement error (m)")
    ax[1].set_title("Head displacement error over the window")
    fig.tight_layout()
    fig.savefig(out / "dead_reckoning.png", dpi=130)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, default=20)
    ap.add_argument("--scenarios", nargs="*", default=SCENARIOS)
    ap.add_argument("--out", default="results_mike")
    ap.add_argument("--jobs", type=int, default=0)
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    jobs = [(s, k) for s in a.scenarios for k in range(a.seeds)]
    with ProcessPoolExecutor(max_workers=a.jobs or None) as ex:
        rows = [r for rs in ex.map(one, jobs) for r in rs]
    summ = summarize(rows)
    (out / "events.json").write_text(json.dumps(rows, indent=1))
    (out / "summary.json").write_text(json.dumps(summ, indent=1))
    lines = [f"# Dead reckoning evaluation\n\n{len(jobs)} runs ({len(a.scenarios)} scenarios x {a.seeds} seeds), "
             f"{summ['events']} accepted impact events. Window: t_onset to t_end + 2 s.\n",
             "| Scenario | Events | Still at end | Displacement error median / p90 (m) | True displacement median (m) "
             "| vs perfect sensors (m) | Net rotation error (deg) | Total rotation error | Impact speed error | vs perfect sensors | True impact speed |",
             "|---|---|---|---|---|---|---|---|---|---|---|"]
    for k, v in summ["per_scenario"].items():
        lines.append(f"| {k} | {v['events']} | {v['still_at_end']} | {v['disp_err_median_m']:.3f} / {v['disp_err_p90_m']:.3f} "
                     f"| {v['disp_true_median_m']:.3f} | {v['disp_err_vs_ideal_median_m']:.3f} | {v['net_rot_err_median_deg']:.2f} | {v['total_rot_err_median_pct']:.1f} % "
                     f"| {v['impact_speed_err_median_mps']:.2f} m/s ({v['impact_speed_err_median_pct']:.1f} %) "
                     f"| {v['impact_speed_err_vs_ideal_median_mps']:.2f} m/s ({v['impact_speed_err_vs_ideal_median_pct']:.1f} %) "
                     f"| {v['impact_speed_true_median_mps']:.2f} m/s |")
    lines.append("\n![dead reckoning](dead_reckoning.png)\n")
    (out / "report.md").write_text("\n".join(lines))
    plots(rows, out)
    print("\n".join(lines))


if __name__ == "__main__":
    main()
