"""Run the streaming detector (and EMS logic) over recorded arrays, sample by sample, exactly as
the ROS node does. Used by run_batch.py / evaluate.py and the tests. Pure Python."""
from __future__ import annotations

import numpy as np

from .detector import DetectorConfig, ImpactDetector
from .ems import EmsAlertManager, EmsConfig

G0 = 9.80665


def run_detector(t, accel, gyro, high_g=None, fsr=None, fsr_t=None, cfg: DetectorConfig | None = None,
                 ems_cfg: EmsConfig | None = None, with_ems: bool = False):
    """Arrays: t (n,), accel/high_g (n,3) m/s^2, gyro (n,3) rad/s, fsr (m,N) N at fsr_t (default t).
    Returns (final_events, preliminary_events, alerts)."""
    det = ImpactDetector(cfg or DetectorConfig())
    ems = EmsAlertManager(ems_cfg) if with_ems else None
    finals, prelims, alerts = [], [], []
    t = np.asarray(t, dtype=float)
    fsr_t = t if fsr_t is None else np.asarray(fsr_t, dtype=float)
    j = 0
    nf = 0 if fsr is None else len(fsr_t)
    for i in range(t.size):
        ti = float(t[i])
        if high_g is not None:
            det.on_high_g(ti, high_g[i])
        while j < nf and fsr_t[j] <= ti:
            det.on_fsr(float(fsr_t[j]), fsr[j])
            j += 1
        evs = det.on_imu(ti, accel[i], gyro[i])
        if ems is not None:
            ems.on_imu(ti, accel[i] / G0, gyro[i])
        for ev in evs:
            (finals if ev["stage"] == "final" else prelims).append(ev)
            if ems is not None:
                alerts.extend(ems.on_event(ev, ti))
        if ems is not None and i % 10 == 0:
            alerts.extend(ems.tick(ti))
    for ev in det.flush():
        finals.append(ev)
        if ems is not None:
            alerts.extend(ems.on_event(ev, float(t[-1])))
    return finals, prelims, alerts


def run_on_sim(res, cfg: DetectorConfig | None = None, with_ems: bool = False, ems_cfg=None):
    s = res.sensors
    return run_detector(s["t"], s["accel"], s["gyro"], s.get("high_g"), s.get("fsr"), None, cfg,
                        ems_cfg, with_ems)
