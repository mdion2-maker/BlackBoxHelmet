import json

import numpy as np

from helmet_sim.simulator import simulate
from impact_detection.blackbox import verify_crash_log, write_crash_log
from impact_detection.ems import CANCELLED, DISPATCHED, PENDING, EmsAlertManager, EmsConfig, posture_from_gravity
from impact_detection.offline import run_on_sim


def fake_event(sev, label, eid=1):
    return dict(event_id=eid, severity=sev, severity_label=label, severity_reasons=["x"], rejected=False,
                t_end=1.0, t_onset=0.99, hic15=800.0, bric=0.5, peak_linear_accel_g=150.0)


def test_severe_alert_countdown_then_dispatch():
    m = EmsAlertManager(EmsConfig(cancel_window_s=10))
    (a,) = m.on_event(fake_event(3, "severe"), 1.0)
    assert a["status"] == PENDING and a["countdown_s"] == 10
    assert m.tick(5.0) == []
    (d,) = m.tick(11.5)
    assert d["status"] == DISPATCHED and "EMS NOTIFIED" in d["message"]
    assert m.tick(20.0) == []  # only once


def test_cancel_stops_dispatch():
    m = EmsAlertManager(EmsConfig(cancel_window_s=10))
    m.on_event(fake_event(3, "severe"), 1.0)
    (c,) = m.cancel(3.0)
    assert c["status"] == CANCELLED
    assert m.tick(30.0) == []


def test_moderate_escalates_only_when_motionless():
    m = EmsAlertManager(EmsConfig(immobility_s=5))
    assert m.on_event(fake_event(2, "moderate"), 1.0) == []
    for i in range(400):  # rider keeps moving for 4 s
        t = 1.0 + i * 0.01
        m.on_imu(t, [0, 0, 1], [0.5, 0, 0])
    assert m.tick(5.0) == []
    for i in range(600):
        t = 5.0 + i * 0.01
        m.on_imu(t, [0, 0, 1], [0, 0, 0])
    (a,) = m.tick(10.5)
    assert a["status"] == PENDING and "no movement" in a["reasons"][0]


def test_rejected_and_low_events_never_alert():
    m = EmsAlertManager()
    ev = fake_event(3, "severe")
    ev["rejected"] = True
    assert m.on_event(ev, 0) == [] and m.on_event(fake_event(1, "low", 2), 0) == []


def test_posture():
    assert posture_from_gravity([0, 0, 1]) == "upright"
    assert posture_from_gravity([0, -1, 0]) == "lying on left side"
    assert posture_from_gravity([1, 0, 0.1]) == "lying face up"


def test_crash_end_to_end_dispatch():
    r = simulate("motorcycle_crash", seed=0)
    _, _, alerts = run_on_sim(r, with_ems=True)
    assert any(a["status"] == PENDING for a in alerts)


def test_blackbox_writes_atomic_verified_log(tmp_path):
    r = simulate("single_high_hit", seed=1)
    (ev,) = run_on_sim(r)[0]
    s = r.sensors
    m = (s["t"] >= ev["window_start"]) & (s["t"] <= ev["window_end"])
    streams = {"/imu/data_raw": (["t", "linear_acceleration.x", "linear_acceleration.y", "linear_acceleration.z",
                                  "angular_velocity.x", "angular_velocity.y", "angular_velocity.z"],
                                 np.column_stack([s["t"][m], s["accel"][m], s["gyro"][m]])),
               "/fsr/array": (["t"] + [f"force.{i}" for i in range(s["fsr"].shape[1])], np.column_stack([s["t"][m], s["fsr"][m]]))}
    out = write_crash_log(tmp_path, ev, streams, {"team": {"/impact/location": {"value": {"x": 1}}}})
    names = {p.name for p in out.iterdir()}
    assert {"summary.json", "report.md", "manifest.json", "imu_data_raw.csv", "fsr_array.csv", "plot.png"} <= names
    assert all(verify_crash_log(out).values())
    summ = json.loads((out / "summary.json").read_text())
    assert summ["event"]["event_id"] == ev["event_id"] and summ["schema_version"]
    assert not any(p.name.startswith(".tmp") for p in tmp_path.iterdir())
    (out / "imu_data_raw.csv").write_text("tampered")
    assert verify_crash_log(out)["imu_data_raw.csv"] is False
