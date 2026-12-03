import math

import numpy as np
import pytest
from scipy.special import gamma

from impact_detection import metrics as M


def half_sine_series(A, T, fs, pad=0.01):
    t = np.arange(-pad, T + pad, 1.0 / fs)
    return t, M.half_sine(t, A, T)


@pytest.mark.parametrize("A,T,fs", [(50, 0.010, 1000), (150, 0.006, 4000), (80, 0.030, 2000),
                                    (20, 0.012, 10000)])
def test_fast_hic_matches_brute_force(A, T, fs):
    t, a = half_sine_series(A, T, fs)
    fast, slow = M.hic(t, a), M.hic_brute_force(t, a)
    assert fast.hic == pytest.approx(slow.hic, rel=1e-9)
    assert fast.t1 == pytest.approx(slow.t1) and fast.t2 == pytest.approx(slow.t2)


def test_fast_hic_matches_brute_force_on_noisy_multi_pulse():
    rng = np.random.default_rng(0)
    t = np.arange(0, 0.08, 1e-3)
    a = M.half_sine(t, 60, 0.01, 0.01) + M.half_sine(t, 90, 0.007, 0.05) + np.abs(rng.normal(0, 1, t.size))
    assert M.hic(t, a).hic == pytest.approx(M.hic_brute_force(t, a).hic, rel=1e-9)


def test_hic_of_short_half_sine_converges_to_continuous_optimum():
    # For T <= 15 ms the optimal window is centred and shorter than T; compare dense sampling with
    # a direct continuous maximisation of the closed-form integral.
    A, T = 100.0, 0.010
    t, a = half_sine_series(A, T, 200000, pad=0.0)
    hic_dense = M.hic(t, a).hic

    def hic_window(w):  # centred window of width w
        t1, t2 = (T - w) / 2, (T + w) / 2
        integral = A * T / math.pi * (math.cos(math.pi * t1 / T) - math.cos(math.pi * t2 / T))
        return w * (integral / w) ** 2.5

    ws = np.linspace(1e-4, T, 20001)
    best = max(hic_window(w) for w in ws)
    assert hic_dense == pytest.approx(best, rel=1e-3)
    # and the full-pulse window value is a strict lower bound
    assert best > T * (2 * A / math.pi) ** 2.5


def test_hic_window_is_limited_to_15ms():
    t = np.arange(0, 0.1, 1e-3)
    a = np.full(t.size, 50.0)
    r = M.hic(t, a)
    assert r.t2 - r.t1 <= 0.015 + 1e-12
    assert r.hic == pytest.approx(0.015 * 50 ** 2.5, rel=1e-9)


def test_hic_edge_cases():
    assert M.hic(np.array([0.0]), np.array([10.0])).hic == 0.0
    assert M.hic(np.arange(5) * 1e-3, np.zeros(5)).hic == 0.0


def test_gsi_half_sine_closed_form():
    A, T = 80.0, 0.01
    t, a = half_sine_series(A, T, 100000, pad=0.0)
    # integral_0^pi sin^2.5 = sqrt(pi) Gamma(1.75) / Gamma(2.25)
    expected = A ** 2.5 * T / math.pi * math.sqrt(math.pi) * gamma(1.75) / gamma(2.25)
    assert M.gsi(t, a) == pytest.approx(expected, rel=1e-4)


def test_bric_unit_at_critical_values():
    assert M.bric(M.BRIC_CRITICAL_CSDM) == pytest.approx(math.sqrt(3))
    assert M.bric([66.25, 0, 0]) == pytest.approx(1.0)
    assert M.bric([0, 0, -42.87]) == pytest.approx(1.0)
    w = np.zeros((100, 3))
    w[50] = [0, 56.45, 0]
    b, peaks = M.bric_from_series(w)
    assert b == pytest.approx(1.0) and peaks[1] == pytest.approx(56.45)


def test_hic_risk_monotonic_and_bounded():
    r = [M.hic_risk(h)["ais3"] for h in (0, 100, 500, 700, 1000, 2000)]
    assert r[0] == 0.0 and all(0 <= x <= 1 for x in r) and r == sorted(r)
    assert 0.15 < M.hic_risk(700)["ais3"] < 0.4


def test_cfc_filter_dc_gain_and_attenuation():
    fs = 1000.0
    t = np.arange(0, 1, 1 / fs)
    x = 3.0 + np.sin(2 * math.pi * 5 * t)
    y = M.cfc_filter(x, fs, 180)
    assert np.allclose(y[100:-100], x[100:-100], atol=0.01)  # passband untouched
    hf = np.sin(2 * math.pi * 450 * t)
    assert np.std(M.cfc_filter(hf, fs, 180)[100:-100]) < 0.35 * np.std(hf)
    assert M.cfc_coefficients(1000.0, 1000) is None  # CFC1000 impossible at 1 kHz


def test_angular_acceleration_of_sine():
    fs = 1000.0
    t = np.arange(0, 1, 1 / fs)
    w = np.column_stack([np.sin(2 * math.pi * 3 * t), 0 * t, 0 * t])
    al = M.angular_acceleration(w, fs)
    assert np.allclose(al[20:-20, 0], 2 * math.pi * 3 * np.cos(2 * math.pi * 3 * t[20:-20]), rtol=0, atol=0.05)


@pytest.mark.parametrize("T", [0.004, 0.008, 0.015])
def test_pulse_shape_recovers_half_sine_duration(T):
    t, a = half_sine_series(100, T, 1000, pad=0.02)
    ps = M.pulse_shape(t, a + 0.0)
    assert ps.duration_s == pytest.approx(T, rel=0.25)
    t, a = half_sine_series(100, T, 20000, pad=0.02)
    assert M.pulse_shape(t, a).duration_s == pytest.approx(T, rel=0.02)
