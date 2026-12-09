"""Mike's head-motion dead reckoning (helmet_dead_reckoning.motion), on synthetic data with
known answers. Pure Python: no ROS."""
import math
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "helmet_dead_reckoning"))
from helmet_dead_reckoning.motion import G, fuse_accel, head_motion  # noqa: E402

FS = 1000.0


def _q_about_z(theta):
    return np.stack([np.cos(theta / 2), 0 * theta, 0 * theta, np.sin(theta / 2)], axis=1)


def _ekf(t, q, every=10):
    return t[::every], q[::every]


def test_fall_onto_ground_gives_impact_speed():
    """Falling at 5 m/s, stopped by a 10 ms half-sine, then lying still."""
    t = np.arange(0.0, 4.0, 1 / FS)
    t0, T, v_in = 1.0, 0.010, 5.0
    f = np.zeros((t.size, 3))
    f[t >= t0 + T, 2] = G                       # resting: the accelerometer reads +1 g up
    pulse = (t >= t0) & (t < t0 + T)
    A = (v_in + G * T) * math.pi / (2 * T)       # area stops the head (and holds against gravity)
    f[pulse, 2] = A * np.sin(math.pi * (t[pulse] - t0) / T)
    q = np.tile([1.0, 0, 0, 0], (t.size, 1))
    tq, qq = _ekf(t, q)
    ev = dict(event_id=7, t_onset=t0, t_end=t0 + T)
    m = head_motion(ev, t, f, np.zeros((t.size, 3)), tq, qq)
    assert m["event_id"] == 7 and m["still_at_end"]
    assert m["velocity_reference"] == "still_at_end"
    assert m["impact_speed_mps"] == pytest.approx(v_in - G * 0.02, rel=0.03)   # 20 ms earlier: slower
    assert m["equivalent_fall_height_m"] == pytest.approx(m["impact_speed_mps"] ** 2 / (2 * G))
    assert abs(m["displacement_m"][2]) < 0.05    # it was already at the ground
    assert m["window_s"] == pytest.approx([t0, t0 + T + 2.0])
    assert m["net_rotation_deg"] == pytest.approx(0.0, abs=1e-6)


def test_moving_at_the_end_integrates_forward_relative_to_start():
    t = np.arange(0.0, 4.0, 1 / FS)
    ax = 3.0                                    # 0.3 g forward: never "still"
    f = np.tile([ax, 0.0, G], (t.size, 1))
    q = np.tile([1.0, 0, 0, 0], (t.size, 1))
    tq, qq = _ekf(t, q)
    ev = dict(event_id=1, t_onset=1.0, t_end=1.0)
    m = head_motion(ev, t, f, np.zeros((t.size, 3)), tq, qq)
    assert not m["still_at_end"] and m["velocity_reference"] == "relative_to_pre_impact"
    ts, t0, t1 = 0.98, 1.0, 3.0
    assert m["displacement_m"] is None
    assert m["displacement_relative_to_pre_impact_m"][0] == pytest.approx(0.5 * ax * ((t1 - ts) ** 2 - (t0 - ts) ** 2), rel=0.01)
    assert "impact_speed_mps" not in m


def test_rotation_net_and_total():
    """Turn +90 deg about z, then back -45 deg: net 45, total 135."""
    t = np.arange(0.0, 4.0, 1 / FS)
    w = np.zeros((t.size, 3))
    rate = math.radians(90.0)
    w[(t >= 1.0) & (t < 2.0), 2] = rate
    w[(t >= 2.0) & (t < 2.5), 2] = -rate
    theta = np.concatenate([[0.0], np.cumsum(0.5 * (w[1:, 2] + w[:-1, 2]) / FS)])
    q = _q_about_z(theta)
    tq, qq = _ekf(t, q)
    f = np.tile([0.0, 0.0, G], (t.size, 1))
    m = head_motion(dict(event_id=2, t_onset=1.0, t_end=1.0), t, f, w, tq, qq)
    assert m["net_rotation_deg"] == pytest.approx(45.0, abs=1.0)
    assert m["total_rotation_deg"] == pytest.approx(135.0, abs=1.0)
    fo = m["final_orientation"]
    assert fo == pytest.approx([math.cos(math.radians(22.5)), 0, 0, math.sin(math.radians(22.5))], abs=0.01)


def test_clipped_samples_use_high_g():
    a = np.array([[0.0, 0.0, 16 * G], [0.0, 0.0, 5 * G]])
    hg = np.array([[0.0, 0.0, 40 * G], [0.0, 0.0, 5.1 * G]])
    f, clip = fuse_accel(a, hg, 16.0)
    assert clip.tolist() == [True, False]
    assert f[0, 2] == pytest.approx(40 * G) and f[1, 2] == pytest.approx(5 * G)


def test_window_not_covered_returns_none():
    t = np.arange(0.0, 2.0, 1 / FS)
    f = np.tile([0.0, 0.0, G], (t.size, 1))
    q = np.tile([1.0, 0, 0, 0], (t.size, 1))
    tq, qq = _ekf(t, q)
    assert head_motion(dict(event_id=3, t_onset=1.5, t_end=1.5), t, f, np.zeros_like(f), tq, qq) is None


def test_late_data_gives_a_shorter_flagged_window():
    t = np.arange(0.0, 2.6, 1 / FS)              # the window wants data up to 3.0 s
    f = np.tile([0.0, 0.0, G], (t.size, 1))
    q = np.tile([1.0, 0, 0, 0], (t.size, 1))
    tq, qq = _ekf(t, q)
    ev = dict(event_id=4, t_onset=1.0, t_end=1.0)
    assert head_motion(ev, t, f, np.zeros_like(f), tq, qq) is None
    m = head_motion(ev, t, f, np.zeros_like(f), tq, qq, partial_ok=True)
    assert m is not None and not m["window_complete"]
    assert m["window_s"][1] == pytest.approx(t[-1], abs=0.02)
