import numpy as np
import pytest

from helmet_sim.scenario import list_scenarios, load_scenario, resolve_scenario
from helmet_sim.simulator import simulate

G = 9.80665
ALL = list_scenarios()


def test_scenario_catalogue():
    required = {"idle", "walking", "riding", "single_low_hit", "single_high_hit", "oblique_hit",
                "repeated_hits", "motorcycle_crash", "helmet_drop"}
    assert required <= set(ALL)


@pytest.mark.parametrize("name", ALL)
def test_every_scenario_runs_and_is_physical(name):
    r = simulate(name, seed=3)
    s, tr = r.sensors, r.truth_out
    n = s["t"].size
    assert n == int(round(r.scenario["duration_s"] * r.scenario.get("sample_rate_hz", 1000)))
    assert np.all(np.diff(s["t"]) > 0)
    for k in ("accel", "gyro", "high_g", "fsr"):
        assert s[k].shape[0] == n and np.all(np.isfinite(s[k]))
    assert np.allclose(np.linalg.norm(tr["q"], axis=1), 1.0, atol=1e-9)
    assert np.all(tr["p"][:, 2] > -0.2)  # never far below the ground
    assert np.all(np.abs(s["accel"]) <= 16 * G + 1e-6)
    assert np.all(s["fsr"] >= 0)


@pytest.mark.parametrize("name", ["single_high_hit", "motorcycle_crash", "helmet_drop"])
def test_seeded_runs_are_reproducible(name):
    a, b = simulate(name, seed=11), simulate(name, seed=11)
    assert np.array_equal(a.sensors["accel"], b.sensors["accel"])
    assert a.labels == b.labels
    c = simulate(name, seed=12)
    assert not np.array_equal(a.sensors["accel"], c.sensors["accel"])


def test_resolution_draws_within_ranges_and_expands_counts():
    spec = load_scenario("repeated_hits")
    for seed in range(20):
        r = resolve_scenario(spec, seed)
        hits = r["impacts"]
        assert 3 <= len(hits) <= 5
        assert all(20 <= h["peak_g"] <= 120 for h in hits)
        times = [h["t_s"] for h in hits[:-1]]
        assert times == sorted(times)


def test_labels_match_commanded_pulse():
    r = simulate("single_high_hit", seed=5)
    (lab,) = r.labels
    cmd = r.scenario["impacts"][0]
    assert lab["should_detect"] and lab["kind"] == "head_impact"
    assert lab["peak_linear_accel_g"] == pytest.approx(cmd["peak_g"], rel=0.05)
    assert lab["duration_s"] == pytest.approx(cmd["duration_ms"] / 1e3)
    assert lab["t_onset"] == pytest.approx(cmd["t_s"], abs=1e-3)


def test_drop_is_unworn_with_free_fall_and_zero_fsr_baseline():
    r = simulate("helmet_drop", seed=2)
    s = r.sensors
    t_imp = r.labels[0]["t_onset"]
    pre = (s["t"] > t_imp - 0.25) & (s["t"] < t_imp - 0.01)
    assert np.all(np.linalg.norm(s["accel"][pre], axis=1) < 0.35 * G)
    assert np.all(~r.truth_out["worn"])
    assert np.median(s["fsr"][s["t"] < 1.0].sum(1)) < 0.5
    assert not any(l["should_detect"] for l in r.labels)


def test_crash_comes_to_rest():
    r = simulate("motorcycle_crash", seed=4)
    assert np.allclose(r.truth_out["v"][-100:], 0.0, atol=1e-6)
    assert r.labels[0]["peak_linear_accel_g"] > 30


def test_contact_force_split_into_normal_and_tangential():
    for seed in range(5):
        (lab,) = simulate("oblique_hit", seed=seed).labels
        n, t, f = lab["contact_normal_force_n"], lab["contact_tangential_force_n"], lab["contact_force_n"]
        assert n ** 2 + t ** 2 == pytest.approx(f ** 2, rel=1e-6)
        assert t > 0.5 * n  # 35-65 deg glancing hits have a big sliding part
    (lab,) = simulate("single_high_hit", seed=0).labels
    assert lab["contact_tangential_force_n"] < 0.5 * lab["contact_normal_force_n"]


def test_random_hits_reach_the_neck_rim():
    els = [L["elevation_deg"] for s in range(40) for L in simulate("single_low_hit", seed=s).labels]
    assert min(els) < -25 and min(els) >= -45.0 - 1e-6
