#!/usr/bin/env python3
"""Score a batch (run_batch.py output): confusion matrices, precision/recall, false-impact
rejection, HIC/BrIC error vs ground truth, latency, plus plots and a markdown report.

    python3 src/tools/evaluate.py results/batch.jsonl --out results/eval
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import _paths  # noqa: F401
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from impact_detection.evaluation import SEV, summarize

NEG_SCENARIOS = {"idle", "walking", "riding", "pothole_ride", "head_shake", "helmet_drop", "helmet_toss",
                 "helmet_tap", "sensor_glitch"}


def load(path):
    runs, meta = [], {}
    with open(path) as f:
        for line in f:
            d = json.loads(line)
            if "_meta" in d:
                meta = d["_meta"]
            else:
                runs.append(d)
    return runs, meta


def fig_confusion(summ, out):
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
    ec = summ["event_counts"]
    tp, fp = ec.get("TP", 0), ec.get("FP", 0)
    lc = summ["label_counts"]
    fn = sum(v for k, v in lc.items() if k.startswith("head_impact:") and k.split(":")[1] in ("missed", "rejected"))
    tn = ec.get("TN", 0)  # triggered false impacts that were correctly rejected
    neg_runs_clean = sum(v.get("runs", 0) for k, v in summ["per_scenario"].items()
                         if k in NEG_SCENARIOS and not v.get("ev_FP"))
    m = np.array([[tp, fn], [fp, tn]])
    ax = axes[0]
    ax.imshow(m, cmap="Blues")
    for (i, j), v in np.ndenumerate(m):
        ax.text(j, i, str(v), ha="center", va="center", fontsize=13, color="white" if v > m.max() / 2 else "black")
    ax.set_xticks([0, 1], ["reported\n(accepted)", "not reported\n(missed / rejected)"])
    ax.set_yticks([0, 1], ["real head impact", "false impact\n(drop, tap, glitch...)"])
    ax.set_title(f"Detection (events)  precision {summ['precision']:.3f}  recall {summ['recall']:.3f}", fontsize=9)
    ax = axes[1]
    cm = np.asarray(summ["severity_confusion"])
    ax.imshow(cm, cmap="Greens")
    for (i, j), v in np.ndenumerate(cm):
        ax.text(j, i, str(v), ha="center", va="center", fontsize=12, color="white" if v > cm.max() / 2 else "black")
    ax.set_xticks(range(4), SEV + ["missed"])
    ax.set_yticks(range(3), SEV)
    ax.set_xlabel("predicted")
    ax.set_ylabel("true (from ground truth)")
    ax.set_title(f"Severity (accepted true impacts)  accuracy {summ['severity_accuracy']:.3f}", fontsize=9)
    fig.tight_layout()
    fig.savefig(out / "confusion.png", dpi=120)
    plt.close(fig)
    return neg_runs_clean


def fig_hic(summ, out):
    pairs = summ["hic_pairs"]
    if not pairs:
        return
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
    ax = axes[0]
    scen = sorted({p[2] for p in pairs})
    cmap = plt.get_cmap("tab10")
    for i, s in enumerate(scen):
        xs = [p[0] for p in pairs if p[2] == s]
        ys = [p[1] for p in pairs if p[2] == s]
        ax.scatter(xs, ys, s=12, color=cmap(i % 10), label=s, alpha=0.8)
    lim = [1, max(max(p[0] for p in pairs), max(p[1] for p in pairs)) * 1.3]
    ax.plot(lim, lim, "k--", lw=0.8)
    for h in (235, 700):
        ax.axvline(h, color="grey", lw=0.6, ls=":")
        ax.axhline(h, color="grey", lw=0.6, ls=":")
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel("HIC15 from ground truth (4 kHz, noise-free)")
    ax.set_ylabel("HIC15 from sensors (1 kHz, noisy, saturating)")
    ax.legend(fontsize=7)
    ax.set_title(f"HIC15: median |error| {summ['hic_pct']['median_abs']:.1f} %, bias {summ['hic_pct']['median']:+.1f} %", fontsize=9)
    ax = axes[1]
    raw = summ["_raw_errors"]
    data = [raw["peak_pct"], raw["hic_pct"], raw["bric_pct"]]
    ax.boxplot(data, labels=["peak g", "HIC15", "BrIC"], showfliers=False)
    ax.axhline(0, color="k", lw=0.6)
    ax.set_ylabel("% error (sensor vs truth)")
    ax.set_title("Metric error distribution (outliers hidden)", fontsize=9)
    fig.tight_layout()
    fig.savefig(out / "hic_error.png", dpi=120)
    plt.close(fig)


def fig_latency(summ, out):
    raw = summ["_raw_errors"]
    fig, axes = plt.subplots(1, 2, figsize=(11, 3.6))
    axes[0].hist(raw["latency_ms"], bins=40, color="tab:blue")
    axes[0].set_xlabel("trigger latency after true onset (ms)")
    axes[0].set_title(f"Detection latency: median {summ['latency_ms']['median']:.2f} ms, "
                      f"p95 {summ['latency_ms']['p95_abs']:.2f} ms", fontsize=9)
    axes[1].hist(raw["onset_err_ms"], bins=40, color="tab:orange")
    axes[1].set_xlabel("estimated onset - true onset (ms)")
    axes[1].set_title(f"Onset-time error: median {summ['onset_err_ms']['median']:+.2f} ms, "
                      f"p95 |err| {summ['onset_err_ms']['p95_abs']:.2f} ms", fontsize=9)
    fig.tight_layout()
    fig.savefig(out / "latency.png", dpi=120)
    plt.close(fig)


def fig_hic_per_scenario(runs, out):
    rows = {}
    for r in runs:
        for L in r["labels"]:
            if L["should_detect"]:
                rows.setdefault(r["scenario"], []).append(L["hic15"])
    if not rows:
        return
    fig, ax = plt.subplots(figsize=(10, 3.8))
    names = sorted(rows)
    ax.boxplot([rows[n] for n in names], labels=names, showfliers=True)
    ax.set_yscale("log")
    for h, lab in ((235, "moderate"), (700, "severe")):
        ax.axhline(h, color="r" if h == 700 else "orange", lw=0.8, ls="--")
        ax.text(len(names) + 0.4, h, lab, fontsize=7, va="center")
    ax.set_ylabel("true HIC15 per impact")
    ax.set_title("HIC15 per scenario (ground truth)", fontsize=9)
    plt.setp(ax.get_xticklabels(), rotation=20, ha="right", fontsize=8)
    fig.tight_layout()
    fig.savefig(out / "hic_per_scenario.png", dpi=120)
    plt.close(fig)


def fig_example(out, scenario="motorcycle_crash", seed=1003):
    from helmet_sim.simulator import simulate
    from impact_detection.offline import run_on_sim
    res = simulate(scenario, seed)
    finals, prelims, _ = run_on_sim(res)
    s = res.sensors
    G = 9.80665
    fig, axes = plt.subplots(3, 1, figsize=(11, 7), sharex=True)
    t = s["t"]
    axes[0].plot(t, np.linalg.norm(s["high_g"], axis=1) / G, lw=0.6, alpha=0.6, color="tab:orange", label="|a| high-g (±200 g)")
    axes[0].plot(t, np.linalg.norm(s["accel"], axis=1) / G, lw=0.7, color="tab:blue", label="|a| low-g (±16 g, incl. gravity)")
    axes[0].plot(res.truth.t, np.linalg.norm(res.truth.a_b, axis=1) / G, "k", lw=0.5, alpha=0.7, label="truth |a_lin| (no gravity)")
    axes[0].axhline(10, color="r", ls=":", lw=0.8, label="trigger floor")
    axes[0].set_ylabel("g")
    axes[0].set_yscale("log")
    axes[0].set_ylim(0.05, 400)
    axes[1].plot(t, s["gyro"], lw=0.7)
    axes[1].set_ylabel("gyro (rad/s)")
    axes[2].plot(t, s["fsr"].sum(1), lw=0.7)
    axes[2].set_ylabel("FSR total (N)")
    axes[2].set_yscale("symlog", linthresh=10)
    for ev in finals:
        for ax in axes:
            ax.axvspan(ev["window_start"], ev["window_end"], color="tab:green" if not ev["rejected"] else "tab:grey", alpha=0.08)
            ax.axvline(ev["t_trigger"], color="r", lw=0.8)
    for L in res.labels:
        axes[0].axvline(L["t_onset"], color="k", ls="--", lw=0.5)
    ph = res.truth_out["phase"]
    names = res.truth_out["phase_names"]
    for k in np.flatnonzero(np.r_[True, np.diff(ph) != 0]):
        axes[2].text(t[k], axes[2].get_ylim()[1] * 0.5, names[ph[k]].split(":")[1], fontsize=7, rotation=90, va="top")
    axes[0].legend(fontsize=7, loc="upper left", ncol=4)
    ev = finals[0] if finals else None
    axes[0].set_title(f"{scenario} seed {seed}: trigger (red) and 2 s pre / post capture window (green)"
                      + (f" — {ev['severity_label']}, HIC15 {ev['hic15']:.0f}, {ev['n_hits']} hits" if ev else ""), fontsize=9)
    axes[2].set_xlabel("time (s)")
    fig.tight_layout()
    fig.savefig(out / "example_crash.png", dpi=120)
    plt.close(fig)


def report(summ, meta, out, neg_clean):
    ps = summ["per_scenario"]
    lines = [
        "# Detection evaluation", "",
        f"Runs: **{summ['n_runs']}** ({len(ps)} scenarios × {meta.get('n', '?')} random seeds). "
        f"Sensor overrides: `{meta.get('overrides') or {}}`, detector overrides: `{meta.get('detector') or {}}`.", "",
        "| Metric | Value |", "|---|---|",
        f"| Precision (accepted events that are real head impacts) | **{summ['precision']:.3f}** |",
        f"| Recall (real head impacts ≥ 10 g reported) | **{summ['recall']:.3f}** |",
        f"| False-impact rejection (triggered non-impacts correctly rejected) | **{summ['false_impact_rejection_rate']:.3f}** |",
        f"| Severity accuracy (low/moderate/severe, accepted true impacts) | **{summ['severity_accuracy']:.3f}** |",
        f"| HIC15 error, median abs / p95 abs / median bias | {summ['hic_pct']['median_abs']:.1f} % / {summ['hic_pct']['p95_abs']:.1f} % / {summ['hic_pct']['median']:+.1f} % |",
        f"| Peak-g error, median abs / bias | {summ['peak_pct']['median_abs']:.1f} % / {summ['peak_pct']['median']:+.1f} % |",
        f"| BrIC error, median abs / bias | {summ['bric_pct']['median_abs']:.1f} % / {summ['bric_pct']['median']:+.1f} % |",
        f"| Trigger latency, median / p95 | {summ['latency_ms']['median']:.2f} ms / {summ['latency_ms']['p95_abs']:.2f} ms |",
        f"| Onset-time error, median / p95 abs | {summ['onset_err_ms']['median']:+.2f} ms / {summ['onset_err_ms']['p95_abs']:.2f} ms |",
        "", f"Event outcomes: `{summ['event_counts']}`  ", f"Rejection reasons: `{summ['rejection_reasons']}`  ",
        f"False-positive causes: `{summ['fp_causes'] or 'none'}`  ", f"EMS alerts: `{summ['alerts']}`", "",
        "## Per scenario", "",
        "| Scenario | Runs | Events TP | Events FP | Events correctly rejected | True impacts detected | Missed | Wrongly rejected | False impacts (labels) rejected | EMS pending |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ]
    for k, v in ps.items():
        lines.append(f"| {k} | {v.get('runs', 0)} | {v.get('ev_TP', 0)} | {v.get('ev_FP', 0)} | {v.get('ev_TN', 0)} | "
                     f"{v.get('lab_pos_detected', 0)} | {v.get('lab_pos_missed', 0)} | {v.get('lab_pos_rejected', 0)} | "
                     f"{v.get('lab_neg_rejected', 0)} | {v.get('alert_PENDING', 0)} |")
    lines += ["", "Severity confusion (rows true low/moderate/severe; cols predicted low/moderate/severe/missed):", "",
              "```", "\n".join("  ".join(f"{x:5d}" for x in row) for row in summ["severity_confusion"]), "```", "",
              "![confusion](confusion.png)", "![hic](hic_error.png)", "![latency](latency.png)",
              "![per-scenario](hic_per_scenario.png)", "![example](example_crash.png)", ""]
    (out / "report.md").write_text("\n".join(lines))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("batch")
    ap.add_argument("--out", default="results/eval")
    ap.add_argument("--no-example", action="store_true")
    a = ap.parse_args(argv)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    runs, meta = load(a.batch)
    summ = summarize(runs)
    neg_clean = fig_confusion(summ, out)
    fig_hic(summ, out)
    fig_latency(summ, out)
    fig_hic_per_scenario(runs, out)
    if not a.no_example:
        fig_example(out)
    report(summ, meta, out, neg_clean)
    js = {k: v for k, v in summ.items() if not k.startswith("_") and k != "hic_pairs"}
    (out / "summary.json").write_text(json.dumps(js, indent=2, default=float))
    print((out / "report.md").read_text().split("## Per scenario")[0])
    print(f"-> {out}/report.md")


if __name__ == "__main__":
    main()
