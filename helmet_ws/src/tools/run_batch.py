#!/usr/bin/env python3
"""Batch-run randomized scenarios through the simulator and the streaming detector (+EMS logic),
in parallel, without ROS. Same detector code as the ROS node.

    python3 src/tools/run_batch.py --n 30 --out results/batch.jsonl
    python3 src/tools/run_batch.py --scenarios single_high_hit helmet_drop --n 50 \
        --sensor-overrides "{noise_scale: 4}" --detector "{floor_g: 8}" --out results/noise4.jsonl
    python3 src/tools/run_batch.py --n 5 --write-logs results/crash_logs   # also write crash logs
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import _paths  # noqa: F401
import numpy as np
import yaml

from helmet_sim.scenario import list_scenarios
from helmet_sim.simulator import simulate
from impact_detection.detector import DetectorConfig
from impact_detection.offline import run_on_sim

LIGHT_EVENT_KEYS = ("event_id", "t_trigger", "t_onset", "t_peak", "t_end", "window_start", "window_end",
                    "duration_s", "n_hits", "peak_linear_accel_g", "peak_angular_velocity", "peak_angular_accel",
                    "hic15", "gsi", "bric", "severity", "severity_label", "used_high_g", "lowg_saturated",
                    "highg_saturated", "gyro_saturated", "worn", "free_fall", "free_fall_s", "rejected",
                    "rejection_reasons", "classification", "detection_latency_s", "fsr_contact",
                    "lowg_peak_g", "highg_peak_g")


def _light(ev):
    return {k: ev.get(k) for k in LIGHT_EVENT_KEYS}


def run_one(job):
    scenario, seed, overrides, det_cfg, log_dir = job
    t0 = time.time()
    res = simulate(scenario, seed, overrides)
    cfg = DetectorConfig.from_dict(det_cfg)
    cfg.sample_rate_hz = res.sensors["fs"]
    finals, prelims, alerts = run_on_sim(res, cfg, with_ems=True)
    if log_dir:
        write_logs(res, finals, Path(log_dir) / f"{scenario}_s{seed}")
    first_prelim = {e["event_id"]: e for e in prelims}
    return dict(
        scenario=scenario, seed=seed, sim_s=time.time() - t0,
        labels=res.labels, events=[_light(e) for e in finals],
        prelim_latency_s={str(k): v["t_trigger"] for k, v in first_prelim.items()},
        alerts=[{k: a[k] for k in ("event_id", "status", "time", "severity_label", "reasons", "posture")} for a in alerts],
    )


def write_logs(res, finals, out):
    from impact_detection.blackbox import write_crash_log
    s = res.sensors
    for ev in finals:
        m = (s["t"] >= ev["window_start"]) & (s["t"] <= ev["window_end"])
        imu_cols = ["t", "linear_acceleration.x", "linear_acceleration.y", "linear_acceleration.z",
                    "angular_velocity.x", "angular_velocity.y", "angular_velocity.z"]
        streams = {"/imu/data_raw": (imu_cols, np.column_stack([s["t"][m], s["accel"][m], s["gyro"][m]]))}
        if s.get("high_g") is not None:
            streams["/imu/high_g"] = (imu_cols[:4], np.column_stack([s["t"][m], s["high_g"][m]]))
        if s.get("fsr") is not None:
            streams["/fsr/array"] = (["t"] + [f"force.{i}" for i in range(s["fsr"].shape[1])],
                                     np.column_stack([s["t"][m], s["fsr"][m]]))
        labels = [L for L in res.labels if ev["window_start"] <= L["t_onset"] <= ev["window_end"]]
        write_crash_log(out, ev, streams, {"simulation": {"scenario": res.scenario.get("name"),
                                                          "seed": res.scenario.get("seed"),
                                                          "labels_in_window": labels}})


def run_batch(scenarios, seeds, overrides=None, det_cfg=None, workers=None, log_dir=None, quiet=False):
    jobs = [(s, int(seed), overrides, det_cfg or {}, log_dir) for s in scenarios for seed in seeds]
    out = []
    t0 = time.time()
    workers = workers or max(1, (os.cpu_count() or 2))
    with ProcessPoolExecutor(max_workers=workers) as ex:
        for i, r in enumerate(ex.map(run_one, jobs, chunksize=2)):
            out.append(r)
            if not quiet and (i + 1) % 25 == 0:
                print(f"  {i + 1}/{len(jobs)} runs ({time.time() - t0:.0f} s)", file=sys.stderr)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--scenarios", nargs="*", default=None, help="default: all")
    ap.add_argument("--n", type=int, default=20, help="seeds per scenario")
    ap.add_argument("--seed0", type=int, default=1000)
    ap.add_argument("--sensor-overrides", default="", help='YAML for the scenario "sensors" block')
    ap.add_argument("--overrides", default="", help="YAML merged into every scenario")
    ap.add_argument("--detector", default="", help="YAML DetectorConfig overrides")
    ap.add_argument("--workers", type=int, default=None)
    ap.add_argument("--write-logs", default=None, help="directory for crash logs")
    ap.add_argument("--out", default="results/batch.jsonl")
    a = ap.parse_args(argv)
    overrides = yaml.safe_load(a.overrides) if a.overrides else {}
    if a.sensor_overrides:
        overrides.setdefault("sensors", {}).update(yaml.safe_load(a.sensor_overrides))
    det = yaml.safe_load(a.detector) if a.detector else {}
    scenarios = a.scenarios or list_scenarios()
    seeds = range(a.seed0, a.seed0 + a.n)
    t0 = time.time()
    runs = run_batch(scenarios, seeds, overrides or None, det, a.workers, a.write_logs)
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    with open(a.out, "w") as f:
        f.write(json.dumps({"_meta": dict(scenarios=scenarios, n=a.n, seed0=a.seed0, overrides=overrides,
                                          detector=det)}) + "\n")
        for r in runs:
            f.write(json.dumps(r, default=float) + "\n")
    print(f"{len(runs)} runs in {time.time() - t0:.0f} s -> {a.out}")


if __name__ == "__main__":
    main()
