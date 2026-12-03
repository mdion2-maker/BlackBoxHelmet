"""EMS alert state machine (stub: never contacts anyone). Pure Python.

  severe, not rejected            -> PENDING immediately (preliminary event is enough)
  moderate + no movement for N s  -> PENDING ("possible loss of consciousness")
  PENDING for cancel_window_s     -> DISPATCHED (stub: logged / published only)
  user cancel during PENDING      -> CANCELLED
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

from .severity import MODERATE, SEVERE

PENDING, CANCELLED, DISPATCHED = "PENDING", "CANCELLED", "DISPATCHED"


@dataclass
class EmsConfig:
    cancel_window_s: float = 15.0
    immobility_s: float = 5.0
    watch_timeout_s: float = 60.0
    motion_gyro_rad_s: float = 0.3
    motion_accel_g: float = 0.15

    @classmethod
    def from_dict(cls, d: dict | None) -> "EmsConfig":
        d = d or {}
        return cls(**{k: float(v) for k, v in d.items() if k in cls.__dataclass_fields__})


@dataclass
class _Alert:
    event_id: int
    status: str
    t_created: float
    severity_label: str
    reasons: list
    event: dict
    posture: str = "unknown"


@dataclass
class _Watch:
    event: dict
    t_start: float
    t_last_motion: float


def posture_from_gravity(up_body) -> str:
    """Describe body posture from the measured 'up' direction (specific force at rest), head frame
    x forward, y left, z up."""
    x, y, z = up_body
    n = math.sqrt(x * x + y * y + z * z)
    if n < 0.5:
        return "unknown (not at rest)"
    x, y, z = x / n, y / n, z / n
    axis = max(((abs(x), "x"), (abs(y), "y"), (abs(z), "z")))[1]
    if axis == "z":
        return "upright" if z > 0 else "inverted"
    if axis == "x":
        return "lying face up" if x > 0 else "lying face down"
    return "lying on right side" if y > 0 else "lying on left side"


class EmsAlertManager:
    def __init__(self, cfg: EmsConfig | None = None):
        self.cfg = cfg or EmsConfig()
        self.alerts: dict[int, _Alert] = {}
        self.watches: dict[int, _Watch] = {}
        self._acc_lp = None  # low-passed accelerometer, g

    # inputs ------------------------------------------------------------
    def on_imu(self, t: float, acc_g, gyro) -> None:
        a = [float(v) for v in acc_g]
        if self._acc_lp is None:
            self._acc_lp = a
        else:
            self._acc_lp = [0.98 * p + 0.02 * v for p, v in zip(self._acc_lp, a)]
        wmag = math.sqrt(sum(float(v) ** 2 for v in gyro))
        amag = math.sqrt(sum(v * v for v in a))
        moving = wmag > self.cfg.motion_gyro_rad_s or abs(amag - 1.0) > self.cfg.motion_accel_g
        if moving:
            for w in self.watches.values():
                if t > w.t_start:
                    w.t_last_motion = t

    def on_event(self, ev: dict, now: float) -> list:
        out = []
        if ev.get("rejected"):
            return out
        eid = int(ev["event_id"])
        if ev["severity"] >= SEVERE and eid not in self.alerts:
            out.append(self._create(ev, now, ["severe impact: " + "; ".join(ev["severity_reasons"])]))
        elif ev["severity"] >= MODERATE and eid not in self.alerts and eid not in self.watches:
            t0 = ev["t_end"]
            self.watches[eid] = _Watch(ev, t0, t0)
        elif eid in self.alerts:
            self.alerts[eid].event = ev  # refresh with the final metrics
        return out

    def cancel(self, now: float, event_id: int | None = None) -> list:
        out = []
        for a in self.alerts.values():
            if a.status == PENDING and (event_id is None or a.event_id == event_id):
                a.status = CANCELLED
                out.append(self._as_dict(a, now))
        return out

    def tick(self, now: float) -> list:
        out = []
        for eid, w in list(self.watches.items()):
            still = now - max(w.t_start, w.t_last_motion)
            if still >= self.cfg.immobility_s:
                del self.watches[eid]
                out.append(self._create(w.event, now, [
                    f"moderate impact followed by no movement for {still:.1f} s "
                    "(possible loss of consciousness)"]))
            elif now - w.t_start > self.cfg.watch_timeout_s:
                del self.watches[eid]
        for a in self.alerts.values():
            if a.status == PENDING and now - a.t_created >= self.cfg.cancel_window_s:
                a.status = DISPATCHED
                a.posture = posture_from_gravity(self._acc_lp) if self._acc_lp else "unknown"
                out.append(self._as_dict(a, now))
        return out

    # helpers -----------------------------------------------------------
    def _create(self, ev, now, reasons) -> dict:
        a = _Alert(int(ev["event_id"]), PENDING, now, ev["severity_label"], reasons, ev,
                   posture_from_gravity(self._acc_lp) if self._acc_lp else "unknown")
        self.alerts[a.event_id] = a
        return self._as_dict(a, now)

    def _as_dict(self, a: _Alert, now: float) -> dict:
        ev = a.event
        remaining = max(0.0, self.cfg.cancel_window_s - (now - a.t_created)) if a.status == PENDING else 0.0
        return dict(
            event_id=a.event_id, status=a.status, time=now, severity_label=a.severity_label,
            reasons=list(a.reasons), countdown_s=remaining, posture=a.posture,
            hic15=ev.get("hic15", 0.0), bric=ev.get("bric", 0.0),
            peak_linear_accel_g=ev.get("peak_linear_accel_g", 0.0),
            t_impact=ev.get("t_onset", 0.0),
            message=self._message(a, ev, remaining),
        )

    @staticmethod
    def _message(a: _Alert, ev: dict, remaining: float) -> str:
        base = (f"{a.severity_label.upper()} head impact (event {a.event_id}): peak "
                f"{ev.get('peak_linear_accel_g', 0):.0f} g, HIC15 {ev.get('hic15', 0):.0f}, "
                f"BrIC {ev.get('bric', 0):.2f}. ")
        if a.status == PENDING:
            return base + f"Calling EMS in {remaining:.0f} s unless cancelled."
        if a.status == CANCELLED:
            return base + "Cancelled by rider."
        return base + f"EMS NOTIFIED (stub). Rider posture: {a.posture}."
