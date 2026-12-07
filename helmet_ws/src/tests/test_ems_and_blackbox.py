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


def test_estimator_summary_lines_up_hits_and_compares():
    from impact_detection.blackbox import ems_report, summarize_impact_estimator
    ev = dict(event_id=1, severity_label="severe", hits=[
        dict(t_onset=10.0, t_end=10.01, peak_linear_accel_g=150.0, hic15=900.0, direction=[-1, 0, 0]),
        dict(t_onset=11.0, t_end=11.01, peak_linear_accel_g=30.0, hic15=20.0, direction=[0, 0, -1])])
    imp = lambda loc, f: dict(location=loc, magnitude_n=f, normal_n=f, tangential_n=0.0,
                              peak_pressure_kpa=200.0, n_sensors=3)
    impacts = [(10.002, [imp([0.12, 0, 0], 3000.0)]), (10.004, [imp([0.12, 0.01, 0], 5000.0)])]
    sev = lambda c, h: dict(peak_linear_g=100.0, hic15=h, severity_index=0.0, bric=0.3, icp_coup_kpa=50.0,
                            severity_class=c)
    severities = [(10.003, sev(2, 300.0)), (10.05, sev(3, 1100.0)), (11.02, sev(1, 15.0))]
    labels = [dict(t_onset_abs=10.0, contact=True, location=[1.0, 0, 0], contact_force_n=6000.0)]
    s = summarize_impact_estimator(ev, impacts, severities, labels)
    h1, h2 = s["hits"]
    assert h1["seen_by_estimator"] and h1["force_n"] == 5000.0 and h1["n_sensors"] == 3
    assert h1["vs_imu_location_deg"] < 6 and h1["vs_true_location_deg"] < 6 and h1["true_force_n"] == 6000.0
    assert h1["estimator_class"] == "severe" and h1["estimator_hic15"] == 1100.0
    assert not h2["seen_by_estimator"] and h2["estimator_class"] == "minor"
    assert s["estimator_severity"] == "severe" and s["severity_agrees"] is True and s["hits_seen"] == 1
    ev.update(peak_linear_accel_g=150.0, rejected=False)
    md = ems_report(ev, {"impact_estimator": s})
    assert "Maggie" in md and "not seen" in md


def test_crash_csv_keeps_sub_millisecond_absolute_time(tmp_path):
    import csv
    t = 1.7966e9 + np.arange(5) * 1e-3
    out = write_crash_log(tmp_path, dict(event_id=3, t_onset=t[0], severity_label="low"),
                          {"/x": (["t", "v"], np.column_stack([t, np.ones(5)]))}, make_plot=False)
    rows = list(csv.reader(open(out / "x.csv")))[1:]
    assert np.allclose([float(r[0]) for r in rows], t, atol=2e-6, rtol=0)
