"""Scoring detections against simulator labels. Pure Python.

Matching: a label is *covered* by an event if its onset lies in [event onset - tol, event end + tol].
  positive label   = worn head impact with true peak >= floor (should_detect)
  dont_care label  = worn head impact just under the floor (never counted either way)
  negative label   = drop / toss / tap / glitch / road bump
Event-level:  accepted + covers a positive          -> TP
              accepted + covers only dont_care      -> ignored
              accepted + otherwise                  -> FP (cause = kinds covered, or 'spurious')
              rejected + covers a positive          -> wrongly rejected (shows up as FN on labels)
              rejected + otherwise                  -> correct rejection (TN)
Label-level:  positive covered by an accepted event -> detected, else FN (missed / rejected)
Precision = TP_events / (TP_events + FP_events); recall = detected positives / positives.
"""
from __future__ import annotations

from collections import Counter, defaultdict

import numpy as np

SEV = ["low", "moderate", "severe"]


def match_run(labels: list, events: list, tol: float = 0.05) -> dict:
    ev_out = []
    covered_by = defaultdict(list)
    for e in events:
        lo, hi = e["t_onset"] - tol, e["t_end"] + tol
        cov = [L for L in labels if lo <= L["t_onset"] <= hi]
        for L in cov:
            covered_by[L["id"]].append(e)
        pos = [L for L in cov if L["should_detect"]]
        dc = [L for L in cov if L.get("dont_care")]
        neg = [L for L in cov if not L["should_detect"] and not L.get("dont_care")]
        if not e["rejected"]:
            if pos:
                outcome = "TP"
            elif dc and not neg:
                outcome = "ignored"
            else:
                outcome = "FP"
        else:
            outcome = "wrongly_rejected" if pos else "TN"
        true_sev = max((L["severity"] for L in pos), default=0)
        first = min(pos, key=lambda L: L["t_onset"]) if pos else None
        worst = max(pos, key=lambda L: L["hic15"]) if pos else None
        ev_out.append(dict(
            event_id=e["event_id"], outcome=outcome, rejected=e["rejected"],
            rejection_reasons=e["rejection_reasons"], classification=e.get("classification"),
            covered_kinds=sorted({L["kind"] for L in cov}) or ["spurious"],
            pred_sev=e["severity"], true_sev=true_sev,
            hic_meas=e["hic15"], hic_true=max((L["hic15"] for L in pos), default=float("nan")),
            peak_meas=e["peak_linear_accel_g"], peak_true=max((L["peak_linear_accel_g"] for L in pos), default=float("nan")),
            bric_meas=e["bric"], bric_true=max((L["bric"] for L in pos), default=float("nan")),
            latency=(e["t_trigger"] - first["t_onset"]) if first else float("nan"),
            onset_err=(e["t_onset"] - first["t_onset"]) if first else float("nan"),
            n_hits=e["n_hits"], n_pos=len(pos), used_high_g=e["used_high_g"],
            worst_true_duration=worst["duration_s"] if worst else float("nan"),
        ))
    lab_out = []
    for L in labels:
        evs = covered_by.get(L["id"], [])
        acc = [e for e in evs if not e["rejected"]]
        if L.get("dont_care"):
            outcome = "dont_care"
        elif L["should_detect"]:
            outcome = "detected" if acc else ("rejected" if evs else "missed")
        else:
            outcome = "false_alarm" if acc else ("rejected" if evs else "ignored")
        lab_out.append(dict(id=L["id"], kind=L["kind"], outcome=outcome, severity=L["severity"],
                            peak_g=L["peak_linear_accel_g"], hic=L["hic15"], duration=L["duration_s"]))
    return dict(events=ev_out, labels=lab_out)


def summarize(runs: list) -> dict:
    """runs: dicts with keys scenario, seed, labels, events (final), alerts."""
    ev_counts = Counter()
    lab_counts = Counter()
    per_scn = defaultdict(Counter)
    sev_cm = np.zeros((3, 4), dtype=int)  # true low/mod/sev  x  pred low/mod/sev/missed
    fp_causes = Counter()
    rej_reasons = Counter()
    errs = defaultdict(list)
    alerts = Counter()
    for r in runs:
        m = match_run(r["labels"], r["events"])
        s = per_scn[r["scenario"]]
        s["runs"] += 1
        for e in m["events"]:
            ev_counts[e["outcome"]] += 1
            s["ev_" + e["outcome"]] += 1
            if e["outcome"] == "FP":
                fp_causes["+".join(e["covered_kinds"])] += 1
            if e["rejected"]:
                for rr in e["rejection_reasons"]:
                    rej_reasons[rr] += 1
            if e["outcome"] == "TP":
                if e["true_sev"] >= 1:
                    sev_cm[e["true_sev"] - 1, e["pred_sev"] - 1] += 1
                if e["hic_true"] > 10:
                    errs["hic_pct"].append(100 * (e["hic_meas"] - e["hic_true"]) / e["hic_true"])
                errs["peak_pct"].append(100 * (e["peak_meas"] - e["peak_true"]) / e["peak_true"])
                if e["bric_true"] > 0.05:
                    errs["bric_pct"].append(100 * (e["bric_meas"] - e["bric_true"]) / e["bric_true"])
                errs["latency_ms"].append(1e3 * e["latency"])
                errs["onset_err_ms"].append(1e3 * e["onset_err"])
                errs["hic_pairs"].append((e["hic_true"], e["hic_meas"], r["scenario"]))
        for L in m["labels"]:
            lab_counts[(L["kind"], L["outcome"])] += 1
            pos = L["outcome"] in ("detected", "missed") or (L["kind"] == "head_impact" and L["outcome"] == "rejected")
            s[("lab_pos_" if pos else "lab_neg_") + L["outcome"]] += 1
            if L["outcome"] in ("missed", "rejected") and L["severity"] >= 1:
                sev_cm[L["severity"] - 1, 3] += 1
        for a in r.get("alerts", []):
            alerts[a["status"]] += 1
            s["alert_" + a["status"]] += 1
    tp, fp = ev_counts["TP"], ev_counts["FP"]
    pos = sum(v for (k, o), v in lab_counts.items() if o in ("detected", "missed", "rejected") and k == "head_impact")
    det = sum(v for (k, o), v in lab_counts.items() if o == "detected")
    neg_events = ev_counts["TN"] + fp
    out = dict(
        n_runs=len(runs), event_counts=dict(ev_counts),
        label_counts={f"{k}:{o}": v for (k, o), v in sorted(lab_counts.items())},
        precision=tp / (tp + fp) if tp + fp else float("nan"),
        recall=det / pos if pos else float("nan"),
        false_impact_rejection_rate=ev_counts["TN"] / neg_events if neg_events else float("nan"),
        severity_confusion=sev_cm.tolist(),
        severity_accuracy=float(np.trace(sev_cm[:, :3]) / max(sev_cm[:, :3].sum(), 1)),
        fp_causes=dict(fp_causes), rejection_reasons=dict(rej_reasons), alerts=dict(alerts),
        per_scenario={k: dict(v) for k, v in sorted(per_scn.items())},
    )
    for k in ("hic_pct", "peak_pct", "bric_pct", "latency_ms", "onset_err_ms"):
        v = np.asarray(errs[k], dtype=float)
        out[k] = dict(n=int(v.size), median=float(np.median(v)) if v.size else float("nan"),
                      median_abs=float(np.median(np.abs(v))) if v.size else float("nan"),
                      p95_abs=float(np.percentile(np.abs(v), 95)) if v.size else float("nan"),
                      mean=float(v.mean()) if v.size else float("nan"))
    out["hic_pairs"] = errs["hic_pairs"]
    out["_raw_errors"] = {k: list(map(float, errs[k])) for k in ("hic_pct", "peak_pct", "bric_pct", "latency_ms", "onset_err_ms")}
    return out
