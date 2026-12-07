"""ROS helpers shared by the nodes and tools: time conversion, generic message flattening
(type-agnostic, so the logger and CSV export work with whatever messages teammates choose), and
ImpactEvent / EmsAlert conversion."""
from __future__ import annotations

import array
import json
import math

import numpy as np
from builtin_interfaces.msg import Time

_STAMP_FIELDS = ("header",)


def stamp_to_sec(stamp) -> float:
    return float(stamp.sec) + float(stamp.nanosec) * 1e-9


def sec_to_stamp(t: float) -> Time:
    sec = math.floor(t)
    ns = int(round((t - sec) * 1e9))
    if ns >= 1_000_000_000:
        sec, ns = sec + 1, ns - 1_000_000_000
    return Time(sec=int(sec), nanosec=int(ns))


def msg_time(msg, fallback: float | None = None) -> float | None:
    h = getattr(msg, "header", None)
    if h is not None and hasattr(h, "stamp"):
        t = stamp_to_sec(h.stamp)
        if t > 0:
            return t
    if hasattr(msg, "clock"):  # rosgraph_msgs/Clock
        return stamp_to_sec(msg.clock)
    return fallback


def _is_msg(v) -> bool:
    return hasattr(v, "get_fields_and_field_types")


def flatten_msg(msg, keep_covariance: bool = False, prefix: str = "", out: dict | None = None) -> dict:
    """Flatten a ROS message into {dotted.field: scalar}. The header is dropped (use msg_time);
    arrays get an index suffix (force.0, force.1, ...)."""
    if out is None:
        out = {}
    for name in msg.get_fields_and_field_types():
        if not prefix and name in _STAMP_FIELDS:
            continue
        if not keep_covariance and "covariance" in name:
            continue
        v = getattr(msg, name)
        key = f"{prefix}{name}"
        if _is_msg(v):
            if type(v).__name__ == "Time" and hasattr(v, "nanosec"):
                out[key] = stamp_to_sec(v)
            else:
                flatten_msg(v, keep_covariance, key + ".", out)
        elif isinstance(v, (list, tuple, array.array, np.ndarray)):
            for i, e in enumerate(v):
                if _is_msg(e):
                    flatten_msg(e, keep_covariance, f"{key}.{i}.", out)
                else:
                    out[f"{key}.{i}"] = e
        else:
            out[key] = v
    return out


def msg_to_dict(msg):
    from rosidl_runtime_py.convert import message_to_ordereddict
    return json.loads(json.dumps(message_to_ordereddict(msg), default=str))


def rows_from_messages(items, keep_covariance: bool = False):
    """items: iterable of (t, msg). Returns (columns, rows) with 't' first; columns are the union
    in first-seen order (missing values left empty)."""
    cols = ["t"]
    seen = {"t"}
    flat = []
    for t, m in items:
        d = flatten_msg(m, keep_covariance)
        for k in d:
            if k not in seen:
                seen.add(k)
                cols.append(k)
        flat.append((t, d))
    rows = [[t] + [d.get(c, "") for c in cols[1:]] for t, d in flat]
    return cols, rows


# ---------------------------------------------------------------- ImpactEvent / EmsAlert
def _v3(msg_v3, xyz):
    msg_v3.x, msg_v3.y, msg_v3.z = (float(xyz[0]), float(xyz[1]), float(xyz[2]))
    return msg_v3


def _f(x, default=0.0):
    try:
        x = float(x)
    except (TypeError, ValueError):
        return default
    return default if math.isnan(x) else x


def event_to_msg(ev: dict, frame_id: str = "head"):
    from helmet_msgs.msg import ImpactEvent
    m = ImpactEvent()
    m.header.stamp = sec_to_stamp(ev["t_trigger"])
    m.header.frame_id = frame_id
    m.event_id = int(ev["event_id"])
    m.stage = m.STAGE_FINAL if ev["stage"] == "final" else m.STAGE_PRELIMINARY
    m.onset = sec_to_stamp(ev["t_onset"])
    m.peak = sec_to_stamp(ev["t_peak"])
    m.end = sec_to_stamp(ev["t_end"])
    m.window_start = sec_to_stamp(ev["window_start"])
    m.window_end = sec_to_stamp(ev["window_end"])
    m.detection_latency_s = _f(ev["detection_latency_s"])
    m.n_hits = int(ev["n_hits"])
    m.hit_onsets_s = [float(h["t_onset"] - ev["t_onset"]) for h in ev["hits"]]
    m.hit_peaks_g = [float(h["peak_linear_accel_g"]) for h in ev["hits"]]
    for k in ("peak_linear_accel_g", "peak_angular_velocity", "peak_angular_accel", "duration_s",
              "hic15", "gsi", "bric", "lowg_peak_g", "highg_peak_g", "fsr_baseline_n", "fsr_peak_n",
              "free_fall_s", "trigger_threshold_g"):
        setattr(m, k, _f(ev.get(k)))
    m.hic15_t1_s = _f(ev["hic15_t1"])
    m.hic15_t2_s = _f(ev["hic15_t2"])
    _v3(m.omega_peaks, ev["omega_peaks"])
    _v3(m.direction, ev["direction"])
    _v3(m.location_estimate, ev["location_estimate"])
    risk = ev.get("injury_risk") or {}
    m.risk_ais2, m.risk_ais3, m.risk_ais4 = (_f(risk.get("ais2")), _f(risk.get("ais3")), _f(risk.get("ais4")))
    m.severity = int(ev["severity"])
    m.severity_label = ev["severity_label"]
    m.severity_reasons = list(ev["severity_reasons"])
    for k in ("used_high_g", "lowg_saturated", "highg_saturated", "gyro_saturated", "fsr_contact",
              "free_fall", "rejected"):
        setattr(m, k, bool(ev.get(k)))
    m.worn = {None: m.WORN_UNKNOWN, True: m.WORN_YES, False: m.WORN_NO}[ev.get("worn")]
    m.rejection_reasons = list(ev["rejection_reasons"])
    m.classification = ev.get("classification", "")
    return m


def alert_to_msg(a: dict, stamp_s: float):
    from helmet_msgs.msg import EmsAlert
    m = EmsAlert()
    m.header.stamp = sec_to_stamp(stamp_s)
    m.event_id = int(a["event_id"])
    m.status = a["status"]
    m.severity_label = a["severity_label"]
    m.countdown_s = float(a["countdown_s"])
    m.reasons = list(a["reasons"])
    m.posture = a["posture"]
    m.hic15, m.bric, m.peak_linear_accel_g = _f(a["hic15"]), _f(a["bric"]), _f(a["peak_linear_accel_g"])
    m.impact_time = sec_to_stamp(a["t_impact"])
    m.latitude = m.longitude = float("nan")
    m.message = a["message"]
    return m


def to_json(obj) -> str:
    def default(o):
        if isinstance(o, np.generic):
            return o.item()
        if isinstance(o, np.ndarray):
            return o.tolist()
        return str(o)

    def clean(o):
        if isinstance(o, float) and (math.isnan(o) or math.isinf(o)):
            return None
        if isinstance(o, dict):
            return {k: clean(v) for k, v in o.items()}
        if isinstance(o, (list, tuple)):
            return [clean(v) for v in o]
        return o
    return json.dumps(clean(obj), default=default)


def spin(node, use_events_executor: bool = True) -> None:
    """Spin with rclpy's EventsExecutor when available (several times less per-callback overhead,
    which is what keeps 1 kHz x 3-topic Python subscribers real-time), else the default."""
    import rclpy
    executor = None
    if use_events_executor:
        try:
            from rclpy.experimental import EventsExecutor
            executor = EventsExecutor()
        except Exception as exc:  # pragma: no cover - older distros
            node.get_logger().warn(f"EventsExecutor unavailable ({exc}); using SingleThreadedExecutor")
    if executor is None:
        executor = rclpy.executors.SingleThreadedExecutor()
    executor.add_node(node)
    try:
        executor.spin()
    except rclpy.executors.ExternalShutdownException:
        pass  # rclpy.try_shutdown() from a callback, or Ctrl-C handled by rclpy
    except RuntimeError:
        # EventsExecutor raises "Unable to convert call argument" when Ctrl-C tears the
        # context down under it; harmless once ROS is shut down, real otherwise
        if rclpy.ok():
            raise
    finally:
        executor.remove_node(node)
