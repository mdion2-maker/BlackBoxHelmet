from impact_detection.evaluation import match_run, summarize


def L(i, t, should=True, kind="head_impact", sev=1, hic=100.0, dc=False):
    return dict(id=i, t_onset=t, should_detect=should, dont_care=dc, kind=kind, severity=sev, hic15=hic,
                peak_linear_accel_g=50.0, bric=0.2, duration_s=0.01)


def E(eid, t0, t1, rejected=False, sev=1):
    return dict(event_id=eid, t_onset=t0, t_end=t1, t_trigger=t0 + 0.001, rejected=rejected,
                rejection_reasons=["x"] if rejected else [], severity=sev, hic15=110.0,
                peak_linear_accel_g=49.0, bric=0.21, n_hits=1, used_high_g=True)


def test_outcomes():
    labels = [L(0, 1.0), L(1, 1.3), L(2, 5.0, should=False, kind="drop_impact"), L(3, 9.0)]
    events = [E(1, 1.0, 1.31), E(2, 5.0, 5.01, rejected=True), E(3, 7.0, 7.01)]
    m = match_run(labels, events)
    assert [e["outcome"] for e in m["events"]] == ["TP", "TN", "FP"]
    assert [l["outcome"] for l in m["labels"]] == ["detected", "detected", "rejected", "missed"]


def test_summary_rates():
    runs = [dict(scenario="a", labels=[L(0, 1.0)], events=[E(1, 1.0, 1.01)], alerts=[]),
            dict(scenario="b", labels=[], events=[E(1, 2.0, 2.01)], alerts=[]),
            dict(scenario="c", labels=[L(0, 1.0)], events=[], alerts=[])]
    s = summarize(runs)
    assert s["precision"] == 0.5 and s["recall"] == 0.5
    assert s["severity_confusion"][0][0] == 1 and s["severity_confusion"][0][3] == 1
