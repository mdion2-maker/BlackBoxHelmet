import math

import numpy as np
import pytest

from helmet_sim.engine import Contact, Truth
from helmet_sim.geometry import quat_from_euler
from helmet_sim.sensor_models import SensorConfig, SensorSuite, fsr_layout, fsr_weights, FsrConfig

G = 9.80665


def static_truth(q, n=4000, fs=4000.0, worn=True, contacts=()):
    t = np.arange(n) / fs
    z = np.zeros((n, 3))
    return Truth(fs, t, np.tile(q, (n, 1)), z.copy(), z.copy(), z.copy(), z.copy(), z.copy(), z.copy(),
                 np.full(n, worn), np.zeros(n, dtype=np.int16), np.full(n, -1), ["0:test"], list(contacts), [])


def quiet_cfg(**kw):
    d = {"accel": {"noise_g": 0, "bias_g": 0, "scale_error": 0, "resolution_g": 0},
         "high_g": {"noise_g": 0, "bias_g": 0, "scale_error": 0, "resolution_g": 0},
         "gyro": {"noise_rad_s": 0, "bias_rad_s": 0, "bias_rw": 0, "scale_error": 0, "resolution_dps": 0},
         "mag": {"noise_t": 0, "hard_iron_t": 0, "soft_iron": 0, "resolution_t": 0},
         "fsr": {"noise_rel": 0, "noise_n": 0, "baseline_fluct": 0}}
    d.update(kw)
    return SensorConfig.from_dict(d)


def test_accelerometer_reads_plus_1g_up_at_rest():
    s = SensorSuite(quiet_cfg(), np.random.default_rng(0)).measure(static_truth([1, 0, 0, 0]), 4)
    assert np.allclose(s["accel"], [0, 0, G], atol=1e-9)
    assert np.allclose(s["gyro"], 0)
    assert s["t"].size == 1000


def test_gravity_rotates_into_body_frame():
    q = quat_from_euler(0.0, math.radians(90), 0.0)  # nose down 90 deg
    s = SensorSuite(quiet_cfg(), np.random.default_rng(0)).measure(static_truth(q), 4)
    assert np.allclose(s["accel"][0], [-G, 0, 0], atol=1e-6)


def test_clipping_and_high_g_channel():
    tr = static_truth([1, 0, 0, 0])
    tr.a_w[:] = [0, 0, 50 * G]
    s = SensorSuite(quiet_cfg(), np.random.default_rng(0)).measure(tr, 4)
    assert np.all(s["accel"][:, 2] == pytest.approx(16 * G))
    assert np.allclose(s["high_g"][:, 2], 51 * G)


def test_mag_magnitude_and_offsets():
    cfg = quiet_cfg()
    s = SensorSuite(cfg, np.random.default_rng(0)).measure(static_truth([1, 0, 0, 0]), 4)
    assert s["mag"].shape[0] == 100  # 100 Hz
    assert np.allclose(np.linalg.norm(s["mag"], axis=1), np.linalg.norm(cfg.mag.field_enu_t), rtol=1e-6)
    s2 = SensorSuite(SensorConfig(), np.random.default_rng(1)).measure(static_truth([1, 0, 0, 0]), 4)
    assert np.linalg.norm(s2["mag"].mean(0) - np.asarray(cfg.mag.field_enu_t)) > 1e-6  # hard iron


def test_gyro_bias_random_walk_grows_like_sqrt_time():
    cfg = SensorConfig.from_dict({"gyro": {"bias_rad_s": 0.0, "bias_rw": 1e-3, "noise_rad_s": 0}})
    ends = []
    for seed in range(200):
        s = SensorSuite(cfg, np.random.default_rng(seed)).measure(static_truth([1, 0, 0, 0], n=40000), 4)
        ends.append(s["gyro_bias_true"][-1, 0])
    assert np.std(ends) == pytest.approx(1e-3 * math.sqrt(10.0), rel=0.2)


def test_fsr_baseline_worn_vs_unworn_and_force_conservation():
    lay = fsr_layout(FsrConfig())
    assert len(lay["names"]) == 13  # Maggie's Fibonacci layout (rim at -45 deg)
    w = fsr_weights(lay, [0, 0, 1], 25.0)
    assert w.sum() == pytest.approx(1.0) and np.argmax(w) == 0  # sensor 0 is the top one
    rings = fsr_layout(FsrConfig(layout="rings"))
    assert len(rings["names"]) == 16 and np.argmax(fsr_weights(rings, [0, 0, 1], 25.0)) == 15
    s_worn = SensorSuite(quiet_cfg(), np.random.default_rng(0)).measure(static_truth([1, 0, 0, 0]), 4)
    s_off = SensorSuite(quiet_cfg(), np.random.default_rng(0)).measure(static_truth([1, 0, 0, 0], worn=False), 4)
    assert s_worn["fsr"].sum(1).min() > 2.0 and np.all(s_off["fsr"] == 0)
    c = Contact(0.1, 0.11, 1000.0, np.array([1.0, 0, 0]), True)
    s = SensorSuite(quiet_cfg(), np.random.default_rng(0)).measure(static_truth([1, 0, 0, 0], worn=False, contacts=[c]), 4)
    peak = s["fsr"].sum(1).max()
    assert 900 < peak <= 1000.0 + 1e-6


def test_noise_scale_zero_is_deterministic_truth():
    cfg = quiet_cfg(noise_scale=0.0)
    a = SensorSuite(cfg, np.random.default_rng(0)).measure(static_truth([1, 0, 0, 0]), 4)["accel"]
    assert np.allclose(a, [0, 0, G])


def test_fsr_layout_matches_maggies_impact_estimator():
    """IDs, positions and areas must equal helmet_impact's, or /helmet/pressure is misread."""
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "helmet_impact"))
    im = pytest.importorskip("helmet_impact.impact_math")
    yaml = pytest.importorskip("yaml")
    cfg_path = Path(__file__).resolve().parent.parent / "helmet_impact" / "config" / "sensor_layout.yaml"
    prm = yaml.safe_load(cfg_path.read_text())["impact_estimator"]["ros__parameters"]
    pts, _, areas = im.fibonacci_layout(prm["lattice_n"], prm["shell_semi_axes_m"], prm["min_elevation_deg"])
    pts = pts + np.array(prm["shell_center_m"])
    lay = fsr_layout(FsrConfig())
    assert np.allclose(lay["shell_points_m"], pts) and np.allclose(lay["area_m2"], areas)
