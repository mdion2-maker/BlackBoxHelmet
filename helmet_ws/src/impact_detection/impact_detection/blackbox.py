"""Black-box crash log writer. Pure Python (matplotlib optional for the plot).

One folder per crash:
  summary.json   event metrics, rejection info, teammates' data, config, schema version
  report.md      human-readable EMS hand-off sheet
  <stream>.csv   raw window of every recorded stream (pre + event + post)
  plot.png       accel / gyro / FSR overview (if matplotlib is available)
  manifest.json  SHA-256 of every file (tamper evidence)
The folder is written under a temporary name and renamed when complete, so a power loss never
leaves a half-written log that looks valid. Oldest logs are pruned beyond `max_events`.
"""
from __future__ import annotations

import csv
import datetime as _dt
import hashlib
import json
import math
import os
import shutil
from pathlib import Path

import numpy as np

SCHEMA_VERSION = "1.0"


def _jsonable(o):
    if isinstance(o, dict):
        return {str(k): _jsonable(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_jsonable(v) for v in o]
    if isinstance(o, np.ndarray):
        return _jsonable(o.tolist())
    if isinstance(o, (np.floating, float)):
        f = float(o)
        return None if math.isnan(f) or math.isinf(f) else f
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.bool_,)):
        return bool(o)
    return o


def _sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def _fmt_time(t: float) -> str:
    try:
        return _dt.datetime.fromtimestamp(t, _dt.timezone.utc).isoformat(timespec="milliseconds")
    except (OverflowError, OSError, ValueError):
        return f"{t:.3f} s"


def write_crash_log(root, event: dict, streams: dict, context: dict | None = None,
                    make_plot: bool = True, max_events: int | None = 200) -> Path:
    """streams: {name: (columns, rows)} with rows an (n, len(columns)) array or list of lists;
    the first column must be time in seconds."""
    root = Path(root)
    root.mkdir(parents=True, exist_ok=True)
    stamp = _dt.datetime.fromtimestamp(event.get("t_onset", 0.0), _dt.timezone.utc) \
        .strftime("%Y%m%dT%H%M%S") if event.get("t_onset", 0) > 1e8 else f"t{event.get('t_onset', 0):08.3f}"
    status = "rejected" if event.get("rejected") else event.get("severity_label", "unknown")
    name = f"crash_{int(event.get('event_id', 0)):04d}_{stamp}_{status}"
    tmp = root / f".tmp_{name}"
    final = root / name
    if tmp.exists():
        shutil.rmtree(tmp)
    tmp.mkdir()

    for sname, (cols, rows) in streams.items():
        fn = tmp / (sname.strip("/").replace("/", "_") + ".csv")
        with open(fn, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(list(cols))
            for r in rows:
                # column 0 is absolute time (~1.8e9 s): fixed-point, or 9 significant digits
                # would round it to 10 s
                w.writerow([(f"{v:.6f}" if i == 0 else f"{v:.9g}") if isinstance(v, (float, np.floating)) else v
                            for i, v in enumerate(r)])

    summary = dict(
        schema_version=SCHEMA_VERSION,
        written_at_utc=_dt.datetime.now(_dt.timezone.utc).isoformat(timespec="seconds"),
        event=event,
        streams={k: dict(columns=list(c), samples=len(r)) for k, (c, r) in streams.items()},
        context=context or {},
    )
    with open(tmp / "summary.json", "w") as f:
        json.dump(_jsonable(summary), f, indent=2)
    with open(tmp / "report.md", "w") as f:
        f.write(ems_report(event, context or {}))
    if make_plot:
        try:
            _plot(tmp / "plot.png", event, streams)
        except Exception as exc:  # plotting must never lose a crash log
            with open(tmp / "plot_error.txt", "w") as f:
                f.write(repr(exc))

    manifest = {p.name: _sha256(p) for p in sorted(tmp.iterdir()) if p.is_file()}
    with open(tmp / "manifest.json", "w") as f:
        json.dump(dict(algorithm="sha256", files=manifest), f, indent=2)
    if final.exists():
        shutil.rmtree(final)
    os.replace(tmp, final)
    if max_events:
        _prune(root, int(max_events))
    return final


def verify_crash_log(folder) -> dict:
    """Return {file: ok} by re-hashing against manifest.json."""
    folder = Path(folder)
    man = json.loads((folder / "manifest.json").read_text())["files"]
    return {name: (folder / name).exists() and _sha256(folder / name) == h for name, h in man.items()}


def _prune(root: Path, keep: int) -> None:
    logs = sorted((p for p in root.iterdir() if p.is_dir() and p.name.startswith("crash_")),
                  key=lambda p: p.stat().st_mtime)
    for p in logs[:-keep] if len(logs) > keep else []:
        shutil.rmtree(p, ignore_errors=True)


def ems_report(ev: dict, ctx: dict) -> str:
    def f(key, fmt="{:.1f}", default="n/a"):
        v = ev.get(key)
        if v is None or (isinstance(v, float) and math.isnan(v)):
            return default
        return fmt.format(v)

    worn = {True: "yes", False: "NO", None: "unknown"}[ev.get("worn")]
    lines = [
        f"# Crash report — event {ev.get('event_id')}",
        "",
        f"**Status:** {'REJECTED (' + ', '.join(ev.get('rejection_reasons', [])) + ')' if ev.get('rejected') else 'ACCEPTED'}  ",
        f"**Severity:** {ev.get('severity_label', 'n/a').upper()}  ",
        f"**Classification:** {ev.get('classification', 'n/a')}  ",
        f"**Impact time:** {_fmt_time(ev.get('t_onset', 0.0))}  ",
        f"**Hits in event:** {ev.get('n_hits')}",
        "",
        "| Metric | Value |",
        "|---|---|",
        f"| Peak linear acceleration | {f('peak_linear_accel_g')} g |",
        f"| Pulse duration | {f('duration_s', '{:.4f}')} s |",
        f"| HIC15 | {f('hic15', '{:.0f}')} |",
        f"| GSI | {f('gsi', '{:.0f}')} |",
        f"| BrIC | {f('bric', '{:.3f}')} |",
        f"| Peak angular velocity | {f('peak_angular_velocity')} rad/s |",
        f"| Peak angular acceleration | {f('peak_angular_accel', '{:.0f}')} rad/s² |",
        f"| Helmet worn | {worn} |",
        f"| Free fall before impact | {'yes (%.2f s)' % ev.get('free_fall_s', 0) if ev.get('free_fall') else 'no'} |",
        f"| High-g channel used | {'yes' if ev.get('used_high_g') else 'no'} |",
        "",
        "**Severity basis:** " + "; ".join(ev.get("severity_reasons", [])),
        "",
    ]
    risk = ev.get("injury_risk") or {}
    if risk:
        lines += ["**Approximate head-injury risk (HIC15 curves):** " +
                  ", ".join(f"AIS{k[-1]}+ {100 * v:.0f}%" for k, v in risk.items()), ""]
    d = ev.get("direction")
    if d:
        lines += [f"**Impact direction (head frame, x fwd / y left / z up):** "
                  f"[{d[0]:+.2f}, {d[1]:+.2f}, {d[2]:+.2f}]", ""]
    if ctx.get("incomplete_topics"):
        lines += [f"> **Incomplete:** these topics had not caught up with the event window when the log "
                  f"was written: {', '.join('`' + t + '`' for t in ctx['incomplete_topics'])}.", ""]
    est = ctx.get("impact_estimator")
    if est and est.get("hits"):
        def g(r, k, fmt):
            v = r.get(k)
            return "–" if v is None else fmt.format(v)
        lines += ["## Pressure-array impact estimate (Maggie's `helmet_impact`)", "",
                  f"Hits seen: {est['hits_seen']} / {est['n_hits']}. Severity: estimator "
                  f"**{est['estimator_severity'] or 'n/a'}**, detector **{est['detector_severity']}** "
                  f"({'agree' if est['severity_agrees'] else 'DISAGREE' if est['severity_agrees'] is False else 'n/a'}).", "",
                  "Location and force are the per-hit fit (`/impact/location`, `/impact/force`) when published, "
                  "else the strongest per-sample centroid (`/helmet/impacts`).", "",
                  "| Hit | Location az / el (deg) | Force (N) | Peak pressure (kPa) | vs IMU location | vs true location | HIC15 det / est | Est. class |",
                  "|---|---|---|---|---|---|---|---|"]
        for i, r in enumerate(est["hits"], 1):
            if not r["seen_by_estimator"]:
                lines.append(f"| {i} | not seen | | | | | {r['detector_hic15']:.0f} / {g(r, 'estimator_hic15', '{:.0f}')} | {r.get('estimator_class', '–')} |")
                continue
            lines.append(f"| {i} | {r['azimuth_deg']:+.0f} / {r['elevation_deg']:+.0f} | {r['force_n']:.0f}"
                         f"{' (true ' + format(r['true_force_n'], '.0f') + ')' if r.get('true_force_n') else ''} | "
                         f"{g(r, 'peak_pressure_kpa', '{:.0f}') if r.get('peak_pressure_kpa') == r.get('peak_pressure_kpa') else '–'} | {g(r, 'vs_imu_location_deg', '{:.0f}°')} | "
                         f"{g(r, 'vs_true_location_deg', '{:.0f}°')} | {r['detector_hic15']:.0f} / "
                         f"{g(r, 'estimator_hic15', '{:.0f}')} | {r.get('estimator_class', '–')} |")
        lines.append("")
    team = ctx.get("team") or {}
    hm = _head_motion(team)
    if hm:
        lines += ["## Head motion after the impact (Mike's `helmet_dead_reckoning`)", "",
                  "| Quantity | Value |", "|---|---|"]
        w = hm.get("window_s") or [0, 0]
        lines.append(f"| Window | {w[1] - w[0]:.2f} s from impact onset |")
        if hm.get("impact_speed_mps") is not None:
            lines.append(f"| Head speed at impact | {hm['impact_speed_mps']:.1f} m/s "
                         f"(like a fall from {hm.get('equivalent_fall_height_m', 0):.1f} m) |")
        d = hm.get("displacement_m")
        if d:
            lines.append(f"| Head displacement | {math.sqrt(sum(x * x for x in d)):.2f} m "
                         f"(down {hm.get('head_drop_m', -d[2]):.2f} m) |")
        else:
            lines.append("| Head displacement | not available: still moving at the end of the window |")
        lines.append(f"| Rotation | {hm.get('net_rotation_deg', 0):.0f}° net, "
                     f"{hm.get('total_rotation_deg', 0):.0f}° in total |")
        lines.append("")
    if team:
        lines += ["## Team data", ""]
        for topic, info in team.items():
            lines.append(f"- `{topic}`: {json.dumps(_jsonable(info.get('value')), default=str)[:400]}")
        lines.append("")
    lines += ["_Simulation project output — not a medical device._", ""]
    return "\n".join(lines)


def _head_motion(team: dict) -> dict | None:
    """The /head_motion/metrics JSON from the team context, parsed (None if absent/invalid)."""
    v = (team.get("/head_motion/metrics") or {}).get("value") or {}
    try:
        d = json.loads(v.get("data", "")) if isinstance(v, dict) else None
    except (TypeError, ValueError):
        return None
    return d if isinstance(d, dict) else None


def _plot(path: Path, ev: dict, streams: dict) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    def find(*names):
        for n in names:
            for k, v in streams.items():
                if k.strip("/").replace("/", "_") == n:
                    return v
        return None

    panels = [("Linear accel (g)", find("imu_data_raw"), ("linear_acceleration.x", "linear_acceleration.y", "linear_acceleration.z"), 1 / 9.80665),
              ("High-g accel (g)", find("imu_high_g"), ("linear_acceleration.x", "linear_acceleration.y", "linear_acceleration.z"), 1 / 9.80665),
              ("Angular velocity (rad/s)", find("imu_data_raw"), ("angular_velocity.x", "angular_velocity.y", "angular_velocity.z"), 1.0),
              ("FSR total (N)", find("fsr_array"), None, 1.0)]
    panels = [p for p in panels if p[1] is not None]
    if not panels:
        return
    fig, axes = plt.subplots(len(panels), 1, figsize=(10, 2.2 * len(panels)), sharex=True)
    axes = np.atleast_1d(axes)
    t0 = ev.get("t_onset", 0.0)
    for ax, (title, (cols, rows), fields, scale) in zip(axes, panels):
        rows = np.asarray(rows, dtype=float)
        if rows.size == 0:
            continue
        t = rows[:, 0] - t0
        cols = list(cols)
        if fields is None:
            fc = [i for i, c in enumerate(cols) if c.startswith("force")]
            ax.plot(t, rows[:, fc].sum(axis=1), lw=0.8)
        else:
            for fld, lab in zip(fields, "xyz"):
                if fld in cols:
                    ax.plot(t, rows[:, cols.index(fld)] * scale, lw=0.8, label=lab)
            ax.legend(loc="upper right", fontsize=7, ncol=3)
        ax.set_ylabel(title, fontsize=8)
        ax.axvline(ev.get("t_trigger", t0) - t0, color="r", ls="--", lw=0.8)
        ax.grid(alpha=0.3)
    axes[-1].set_xlabel("time from impact onset (s)")
    status = "REJECTED: " + ", ".join(ev.get("rejection_reasons", [])) if ev.get("rejected") else ev.get("severity_label", "")
    axes[0].set_title(f"Event {ev.get('event_id')} — {status} — peak {ev.get('peak_linear_accel_g', 0):.0f} g, "
                      f"HIC15 {ev.get('hic15', 0):.0f}, BrIC {ev.get('bric', 0):.2f}", fontsize=9)
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)


# ------------------------------------------------------------- Maggie's impact_estimator
MAGGIE_CLASSES = {0: "none", 1: "minor", 2: "moderate", 3: "severe"}


def _angle_deg(a, b):
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    na, nb = np.linalg.norm(a), np.linalg.norm(b)
    if na == 0 or nb == 0:
        return None
    return float(np.degrees(np.arccos(np.clip(a @ b / (na * nb), -1.0, 1.0))))


def summarize_impact_estimator(ev: dict, impacts: list, severities: list, labels: list | None = None,
                               sev_lag_s: float = 0.15, per_hit: list | None = None) -> dict:
    """Line up Maggie's helmet_impact output with each hit of a detector event.

    impacts:    [(t, [dict(location=[x,y,z] m, magnitude_n, normal_n, tangential_n,
                           peak_pressure_kpa, n_sensors), ...]), ...]   one per non-empty ImpactArray
    severities: [(t, dict(peak_linear_g, hic15, severity_index, bric, icp_coup_kpa, severity_class))]
    labels:     simulation labels with absolute onset (t_onset_abs) and true contact `location`.
    per_hit:    [(t, unit_location, force_n)] from /impact/location + /impact/force (one per hit,
                least-squares fit). Preferred over the per-sample centroid when present.
    Her severity is recomputed over a trailing IMU window, so the worst value in the
    `sev_lag_s` after each hit is used.
    """
    hits_out = []
    for h in ev.get("hits", []):
        t0, t1 = h["t_onset"] - 0.005, h["t_end"] + 0.02
        cands = [(t, i) for t, arr in impacts if t0 <= t <= t1 for i in arr]
        sev = [s for t, s in severities if h["t_onset"] - 0.005 <= t <= h["t_end"] + sev_lag_s]
        row = dict(t_onset=h["t_onset"], detector_peak_g=h["peak_linear_accel_g"], detector_hic15=h["hic15"],
                   seen_by_estimator=bool(cands))
        fits = [(t, u, f) for t, u, f in (per_hit or []) if t0 <= t <= h["t_end"] + 0.03]
        if cands or fits:
            row["seen_by_estimator"] = True
        if cands:
            t_b, best = max(cands, key=lambda x: x[1]["magnitude_n"])
            loc = best["location"]
            az = float(np.degrees(np.arctan2(loc[1], loc[0])))
            el = float(np.degrees(np.arctan2(loc[2], np.hypot(loc[0], loc[1]))))
            row.update(location_m=list(loc), azimuth_deg=az, elevation_deg=el,
                       force_n=best["magnitude_n"], normal_n=best["normal_n"],
                       tangential_n=best["tangential_n"], peak_pressure_kpa=best["peak_pressure_kpa"],
                       n_sensors=best["n_sensors"],
                       vs_imu_location_deg=_angle_deg(loc, -np.asarray(h.get("direction", [0, 0, 0]))))
            if labels:
                near = [L for L in labels if abs(L.get("t_onset_abs", -1e9) - h["t_onset"]) < 0.01 and L.get("contact")]
                if near:
                    row["vs_true_location_deg"] = _angle_deg(loc, near[0]["location"])
                    row["true_force_n"] = near[0].get("contact_force_n")
        if fits:  # per-hit fitted location / force replaces the centroid numbers
            _, u, f = max(fits, key=lambda x: x[2] if x[2] == x[2] else -1.0)
            row.update(location_source="fit", azimuth_deg=float(np.degrees(np.arctan2(u[1], u[0]))),
                       elevation_deg=float(np.degrees(np.arcsin(np.clip(u[2], -1, 1)))), force_n=float(f),
                       vs_imu_location_deg=_angle_deg(u, -np.asarray(h.get("direction", [0, 0, 0]))))
            row.setdefault("normal_n", float(f))
            row.setdefault("peak_pressure_kpa", float("nan"))
            row.setdefault("n_sensors", 0)
            if labels:
                near = [L for L in labels if abs(L.get("t_onset_abs", -1e9) - h["t_onset"]) < 0.01 and L.get("contact")]
                if near:
                    row["vs_true_location_deg"] = _angle_deg(u, near[0]["location"])
                    row["true_force_n"] = near[0].get("contact_force_n")
        elif cands:
            row["location_source"] = "centroid"
        if sev:
            worst = max(sev, key=lambda s: (s["severity_class"], s["hic15"]))
            row.update(estimator_peak_g=max(s["peak_linear_g"] for s in sev),
                       estimator_hic15=max(s["hic15"] for s in sev),
                       estimator_bric=max(s["bric"] for s in sev),
                       estimator_si=max(s["severity_index"] for s in sev),
                       estimator_icp_kpa=max(s["icp_coup_kpa"] for s in sev),
                       estimator_class=MAGGIE_CLASSES.get(int(worst["severity_class"]), "?"))
        hits_out.append(row)
    classes = [r["estimator_class"] for r in hits_out if "estimator_class" in r]
    order = ["none", "minor", "moderate", "severe"]
    est = max(classes, key=order.index) if classes else None
    det = ev.get("severity_label")
    # her "minor" sits between our low and moderate; compare on moderate / severe only
    agree = None if est is None else ((est == "severe") == (det == "severe") and
                                      (est in ("moderate", "severe")) == (det in ("moderate", "severe")))
    return dict(hits=hits_out, estimator_severity=est, detector_severity=det, severity_agrees=agree,
                hits_seen=sum(r["seen_by_estimator"] for r in hits_out), n_hits=len(hits_out))
