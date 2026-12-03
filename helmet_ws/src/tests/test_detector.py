import numpy as np
import pytest

from helmet_sim.simulator import simulate
from impact_detection.detector import DetectorConfig, ImpactDetector, TimeRing
from impact_detection.offline import run_on_sim


def accepted(evs):
    return [e for e in evs if not e["rejected"]]


def test_time_ring_wraps_and_windows():
    r = TimeRing(5, 1)
    for i in range(8):
        r.push(float(i), [i])
    t, x = r.window(4, 6)
    assert t.tolist() == [4, 5, 6] and x[:, 0].tolist() == [4, 5, 6]
    assert r.last_t == 7


@pytest.mark.parametrize("scenario", ["idle", "walking", "riding", "pothole_ride", "head_shake"])
@pytest.mark.parametrize("seed", [0, 1])
def test_no_events_during_normal_activity(scenario, seed):
    finals, prelims, _ = run_on_sim(simulate(scenario, seed=seed))
    assert finals == [] and prelims == []


@pytest.mark.parametrize("seed", range(4))
def test_single_high_hit_detected_accurately(seed):
    r = simulate("single_high_hit", seed=seed)
    (lab,) = r.labels
    finals, prelims, _ = run_on_sim(r)
    (ev,) = accepted(finals)
    assert ev["n_hits"] == 1 and ev["used_high_g"]
    assert abs(ev["t_onset"] - lab["t_onset"]) < 0.003
    assert 0 <= ev["t_trigger"] - lab["t_onset"] < 0.005
    assert ev["peak_linear_accel_g"] == pytest.approx(lab["peak_linear_accel_g"], rel=0.15)
    assert ev["hic15"] == pytest.approx(lab["hic15"], rel=0.30)
    assert ev["bric"] == pytest.approx(lab["bric"], rel=0.25, abs=0.05)
    assert ev["worn"] is True and not ev["free_fall"]
    # preliminary comes out within ~100 ms of the impact, final after the 2 s post window
    (pre,) = prelims
    assert pre["stage"] == "preliminary"


def test_low_hit_uses_low_g_channel():
    for seed in range(6):
        r = simulate("single_low_hit", seed=seed)
        if r.labels[0]["peak_linear_accel_g"] < 14:
            (ev,) = accepted(run_on_sim(r)[0])
            assert not ev["used_high_g"]
            return
    pytest.skip("no sub-saturation draw")


def test_repeated_hits_merge_and_isolated_hit_is_separate():
    r = simulate("repeated_hits", seed=1)
    finals = accepted(run_on_sim(r)[0])
    assert len(finals) == 2
    assert finals[0]["n_hits"] == len(r.labels) - 1 and finals[1]["n_hits"] == 1


@pytest.mark.parametrize("scenario,reason", [("helmet_drop", "helmet_not_worn"),
                                             ("helmet_toss", "helmet_not_worn"),
                                             ("sensor_glitch", None)])
@pytest.mark.parametrize("seed", range(3))
def test_false_impacts_are_rejected(scenario, reason, seed):
    finals = run_on_sim(simulate(scenario, seed=seed))[0]
    assert accepted(finals) == []
    if reason:
        assert all(reason in e["rejection_reasons"] for e in finals)


def test_drop_is_classified_as_dropped_with_free_fall():
    (ev,) = run_on_sim(simulate("helmet_drop", seed=0))[0]
    assert ev["classification"] == "dropped_helmet" and ev["free_fall"] and ev["worn"] is False


def test_taps_rejected_as_too_short():
    for seed in range(5):
        finals = run_on_sim(simulate("helmet_tap", seed=seed))[0]
        assert accepted(finals) == []
        for e in finals:
            assert "pulse_too_short" in e["rejection_reasons"]


@pytest.mark.parametrize("seed", range(3))
def test_worn_fall_from_height_is_detected_despite_free_fall(seed):
    finals = run_on_sim(simulate("fall_from_height_worn", seed=seed))[0]
    (ev,) = accepted(finals)
    assert ev["free_fall"] and ev["worn"] is True


def test_drop_without_fsr_is_still_rejected_by_free_fall():
    r = simulate("helmet_drop", seed=1)
    r.sensors["fsr"] = None
    (ev,) = run_on_sim(r)[0]
    assert ev["worn"] is None and "free_fall_before_impact" in ev["rejection_reasons"]


@pytest.mark.parametrize("seed", range(3))
def test_crash_produces_one_severe_or_moderate_accepted_event(seed):
    r = simulate("motorcycle_crash", seed=seed)
    finals = accepted(run_on_sim(r)[0])
    assert len(finals) >= 1
    assert finals[0]["severity"] == max(l["severity"] for l in r.labels if l["should_detect"]) or \
        abs(finals[0]["severity"] - max(l["severity"] for l in r.labels)) <= 1


def test_saturated_low_g_without_high_g_is_flagged():
    r = simulate("single_high_hit", seed=2)
    r.sensors["high_g"] = None
    (ev,) = run_on_sim(r)[0]
    assert ev["lowg_saturated"] and not ev["used_high_g"]


def test_lever_arm_compensation_reduces_error():
    over = {"sensors": {"imu_lever_arm_m": [0.0, 0.0, 0.10]}}
    errs = {}
    for comp in (False, True):
        e = []
        for seed in range(4):
            r = simulate("oblique_hit", seed=seed, overrides=over)
            cfg = DetectorConfig(imu_lever_arm_m=(0.0, 0.0, 0.10) if comp else (0.0, 0.0, 0.0))
            (ev,) = accepted(run_on_sim(r, cfg)[0])
            e.append(abs(ev["peak_linear_accel_g"] - r.labels[0]["peak_linear_accel_g"]) / r.labels[0]["peak_linear_accel_g"])
        errs[comp] = np.mean(e)
    assert errs[True] < errs[False]


def test_dynamic_threshold_rises_with_vibration():
    det = ImpactDetector(DetectorConfig(floor_g=2.0, k_sigma=6.0))
    rng = np.random.default_rng(0)
    for i in range(1500):
        det.on_imu(i / 1000, [0, 0, 9.80665 + rng.normal(0, 8.0)], [0, 0, 0])
    thr, mu, sd = det._threshold(1.5)
    assert thr > 2.0 and thr == pytest.approx(mu + 6 * sd)


def test_lagging_high_g_and_fsr_streams_give_same_result():
    """ROS delivers topics independently; a 40 ms lag on high-g / FSR must not change the event."""
    r = simulate("single_high_hit", seed=3)
    s = r.sensors
    ref = run_on_sim(r)[0][0]
    det = ImpactDetector(DetectorConfig())
    lag = 40
    out = []
    for i in range(s["t"].size):
        out += det.on_imu(s["t"][i], s["accel"][i], s["gyro"][i])
        if i >= lag:
            det.on_high_g(s["t"][i - lag], s["high_g"][i - lag])
            det.on_fsr(s["t"][i - lag], s["fsr"][i - lag])
    out += det.flush()
    (ev,) = [e for e in out if e["stage"] == "final"]
    assert ev["used_high_g"] and not ev["rejected"]
    assert ev["hic15"] == pytest.approx(ref["hic15"], rel=1e-9)
    (pre,) = [e for e in out if e["stage"] == "preliminary"]
    assert pre["hic15"] == pytest.approx(ref["hic15"], rel=1e-9)


@pytest.mark.parametrize("seed", range(3))
def test_wear_check_and_glitch_check_survive_10x_sensor_noise(seed):
    over = {"sensors": {"noise_scale": 10}}
    for scenario in ("helmet_drop", "sensor_glitch"):
        assert accepted(run_on_sim(simulate(scenario, seed=seed, overrides=over))[0]) == []
    (ev,) = accepted(run_on_sim(simulate("single_high_hit", seed=seed, overrides=over))[0])
    assert ev["worn"] is True
