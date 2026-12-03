#!/usr/bin/env python3
"""Parameter sweeps: how detection and metric accuracy degrade with sensor quality and tuning.

    python3 src/tools/sweep.py --n 12 --out results/sweeps            # all sweeps
    python3 src/tools/sweep.py --only noise floor --n 20

Each sweep re-runs a scenario subset with fresh seeds per value and records precision, recall,
false-impact rejection, HIC15 / peak / BrIC error.
"""
from __future__ import annotations

import argparse
import json
import math
import time
from pathlib import Path

import _paths  # noqa: F401
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from impact_detection.evaluation import summarize
from run_batch import run_batch

HITS = ["single_low_hit", "single_high_hit", "oblique_hit", "repeated_hits", "motorcycle_crash"]
FALSE = ["helmet_drop", "helmet_toss", "helmet_tap", "sensor_glitch"]
QUIET = ["walking", "riding", "pothole_ride"]

# name: (title, x label, values, scenario list, fn(value) -> (scenario overrides, detector overrides), log-x)
SWEEPS = {
    "noise": ("Sensor noise multiplier", "noise x nominal", [1, 3, 10, 30, 100],
              HITS + FALSE + QUIET, lambda v: ({"sensors": {"noise_scale": v}}, {}), True),
    "floor": ("Absolute trigger floor", "floor (g)", [4, 6, 8, 10, 13, 16, 20, 30],
              ["single_low_hit", "repeated_hits", "offroad_ride", "pothole_ride", "walking"],
              lambda v: (None, {"floor_g": v}), False),
    "k_sigma": ("Dynamic threshold k (floor lowered to 4 g, off-road vibration)", "k", [0, 2, 4, 6, 8, 12],
                ["offroad_ride", "riding", "pothole_ride", "single_low_hit"],
                lambda v: (None, {"floor_g": 4.0, "k_sigma": v}), False),
    "min_pulse": ("Minimum pulse duration (taps vs real hits)", "min pulse (ms)", [1.0, 2.0, 3.0, 4.0, 5.0, 6.0],
                  ["helmet_tap", "sensor_glitch", "single_high_hit", "oblique_hit", "repeated_hits"],
                  lambda v: (None, {"min_pulse_ms": v}), False),
    "rate": ("IMU sample rate (internal truth fixed at 8 kHz)", "sample rate (Hz)", [1000, 2000, 4000],
             ["single_high_hit", "helmet_tap", "oblique_hit", "helmet_drop"],
             lambda v: ({"sample_rate_hz": v, "oversample": int(8000 // v)}, {"sample_rate_hz": float(v)}), True),
    "highg_range": ("High-g accelerometer range", "range (g)", [100, 200, 400],
                    ["single_high_hit", "fall_from_height_worn", "motorcycle_crash"],
                    lambda v: ({"sensors": {"high_g": {"range_g": v, "resolution_g": 0.049 * v / 200}}},
                               {"highg_range_g": float(v)}), True),
    "gyro_range": ("Gyro range (BrIC)", "range (dps)", [1000, 2000, 4000],
                   ["oblique_hit", "single_high_hit", "motorcycle_crash"],
                   lambda v: ({"sensors": {"gyro": {"range_dps": v, "resolution_dps": v / 32768}}},
                              {"gyro_range_rad_s": math.radians(v)}), True),
    "lever_arm": ("IMU 10 cm above head CG: compensation off vs on", "compensated (0 = no, 1 = yes)", [0, 1],
                  ["oblique_hit", "single_high_hit", "motorcycle_crash", "head_shake"],
                  lambda v: ({"sensors": {"imu_lever_arm_m": [0.0, 0.0, 0.10]}},
                             {"imu_lever_arm_m": [0.0, 0.0, 0.10 * v]}), False),
    "fsr": ("FSR array working vs failed (wear check unavailable)", "FSR (0 = failed, 1 = ok)", [0, 1],
            ["helmet_drop", "helmet_toss", "fall_from_height_worn", "motorcycle_crash", "single_high_hit"],
            lambda v: ({"sensors": {"fsr": {"enabled": bool(v)}}}, {}), False),
}


def run_sweep(name, n, seed0, workers):
    title, xl, values, scen, fn, logx = SWEEPS[name]
    rows = []
    for i, v in enumerate(values):
        ov, det = fn(v)
        runs = run_batch(scen, range(seed0 + 100 * i, seed0 + 100 * i + n), ov, det, workers, quiet=True)
        s = summarize(runs)
        rows.append(dict(value=v, precision=s["precision"], recall=s["recall"],
                         rejection=s["false_impact_rejection_rate"], sev_acc=s["severity_accuracy"],
                         hic_err=s["hic_pct"]["median_abs"], hic_bias=s["hic_pct"]["median"],
                         hic_p95=s["hic_pct"]["p95_abs"], peak_err=s["peak_pct"]["median_abs"],
                         bric_err=s["bric_pct"]["median_abs"], bric_bias=s["bric_pct"]["median"],
                         fp=s["event_counts"].get("FP", 0), tp=s["event_counts"].get("TP", 0),
                         fp_causes=s["fp_causes"], n_runs=len(runs)))
        print(f"  {name}={v}: P {rows[-1]['precision']:.3f} R {rows[-1]['recall']:.3f} "
              f"rej {rows[-1]['rejection']:.3f} HIC err {rows[-1]['hic_err']:.1f}% BrIC err {rows[-1]['bric_err']:.1f}% "
              f"FP {rows[-1]['fp']} {rows[-1]['fp_causes']}")
    return dict(name=name, title=title, xlabel=xl, logx=logx, scenarios=scen, rows=rows)


def plot(results, out):
    k = len(results)
    cols = 3
    rws = math.ceil(k / cols)
    fig, axes = plt.subplots(rws, cols, figsize=(5.2 * cols, 3.6 * rws), squeeze=False)
    for ax, res in zip(axes.flat, results):
        x = [r["value"] for r in res["rows"]]
        ax.plot(x, [r["precision"] for r in res["rows"]], "o-", label="precision")
        ax.plot(x, [r["recall"] for r in res["rows"]], "s-", label="recall")
        ax.plot(x, [r["rejection"] for r in res["rows"]], "^-", label="false-impact rejection")
        ax.set_ylim(-0.05, 1.08)
        ax.set_xlabel(res["xlabel"], fontsize=8)
        if res["logx"]:
            ax.set_xscale("log")
        ax2 = ax.twinx()
        ax2.plot(x, [r["hic_err"] for r in res["rows"]], "d--", color="tab:red", label="HIC15 |err| %")
        ax2.plot(x, [r["bric_err"] for r in res["rows"]], "x--", color="tab:purple", label="BrIC |err| %")
        ax2.set_ylabel("median |error| %", fontsize=8, color="tab:red")
        ax.set_title(res["title"], fontsize=8.5)
        ax.grid(alpha=0.3)
        if res is results[0]:
            h1, l1 = ax.get_legend_handles_labels()
            h2, l2 = ax2.get_legend_handles_labels()
            ax.legend(h1 + h2, l1 + l2, fontsize=6.5, loc="lower left")
    for ax in list(axes.flat)[k:]:
        ax.axis("off")
    fig.tight_layout()
    fig.savefig(out / "sweeps.png", dpi=115)
    plt.close(fig)


def table(results, out):
    lines = ["# Parameter sweeps", ""]
    for res in results:
        lines += [f"## {res['title']}", f"Scenarios: {', '.join(res['scenarios'])}", "",
                  f"| {res['xlabel']} | precision | recall | false-impact rejection | severity acc. | HIC15 med/p95 abs err | HIC bias | peak-g err | BrIC err | BrIC bias | FP causes |",
                  "|---|---|---|---|---|---|---|---|---|---|---|"]
        for r in res["rows"]:
            lines.append(f"| {r['value']} | {r['precision']:.3f} | {r['recall']:.3f} | {r['rejection']:.3f} | {r['sev_acc']:.3f} | "
                         f"{r['hic_err']:.1f} / {r['hic_p95']:.1f} % | {r['hic_bias']:+.1f} % | {r['peak_err']:.1f} % | "
                         f"{r['bric_err']:.1f} % | {r['bric_bias']:+.1f} % | {r['fp_causes'] or '-'} |")
        lines.append("")
    lines.append("![sweeps](sweeps.png)")
    (out / "sweeps.md").write_text("\n".join(lines))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--only", nargs="*", choices=list(SWEEPS))
    ap.add_argument("--n", type=int, default=12)
    ap.add_argument("--seed0", type=int, default=50000)
    ap.add_argument("--workers", type=int, default=None)
    ap.add_argument("--out", default="results/sweeps")
    a = ap.parse_args(argv)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    results = []
    t0 = time.time()
    for name in a.only or list(SWEEPS):
        print(f"[{name}] {SWEEPS[name][0]}")
        results.append(run_sweep(name, a.n, a.seed0, a.workers))
        (out / "sweeps.json").write_text(json.dumps(results, indent=1, default=float))
    plot(results, out)
    table(results, out)
    print(f"done in {time.time() - t0:.0f} s -> {out}/sweeps.md")


if __name__ == "__main__":
    main()
