"""Head-injury metrics. Pure numpy/scipy, no ROS imports.

Conventions: linear acceleration in g, angular velocity in rad/s, time in s.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np
from scipy.signal import filtfilt, savgol_filter

G0 = 9.80665  # standard gravity, m/s^2
_trapz = getattr(np, "trapezoid", None) or np.trapz

# Takhounts et al. 2013 (Stapp Car Crash J. 57), CSDM-based critical angular velocities, rad/s.
# The MPS-based set is (66.30, 53.80, 41.50). Verify against the paper before citing.
BRIC_CRITICAL_CSDM = (66.25, 56.45, 42.87)

# NHTSA head injury risk curves vs HIC15 (Kleinberger et al. 1998 / FMVSS 208 final rule):
#   P(AIS >= n) = 1 / (1 + exp(alpha + 200/HIC - beta*HIC))   -- verify before citing.
HIC_RISK_COEFFS = {
    "ais2": (2.49, 0.00483),
    "ais3": (3.39, 0.00372),
    "ais4": (4.90, 0.00351),
    "ais5": (7.82, 0.00429),
}


@dataclass
class HicResult:
    hic: float
    t1: float  # window start, s (same time base as input)
    t2: float  # window end, s


def cumulative_integral(t: np.ndarray, a: np.ndarray) -> np.ndarray:
    """Trapezoidal cumulative integral, V[0] = 0, same length as input."""
    t = np.asarray(t, dtype=float)
    a = np.asarray(a, dtype=float)
    v = np.zeros_like(a)
    if a.size > 1:
        v[1:] = np.cumsum(0.5 * (a[1:] + a[:-1]) * np.diff(t))
    return v


def hic(t, a_g, max_window_s: float = 0.015) -> HicResult:
    """HIC over all windows t2 - t1 <= max_window_s, O(n * w) using a cumulative integral.

    HIC = max (t2 - t1) * [ (1/(t2 - t1)) * integral_{t1}^{t2} a dt ] ^ 2.5
    `a_g` is the resultant linear acceleration in g (non-negative).
    """
    t = np.asarray(t, dtype=float)
    a = np.asarray(a_g, dtype=float)
    n = a.size
    if n < 2:
        return HicResult(0.0, float(t[0]) if n else 0.0, float(t[0]) if n else 0.0)
    v = cumulative_integral(t, a)
    dt_min = float(np.min(np.diff(t)))
    max_lag = min(n - 1, int(math.floor(max_window_s / dt_min + 1e-9)))
    best, bi, bj = 0.0, 0, 0
    eps = 1e-12
    for lag in range(1, max_lag + 1):
        dt = t[lag:] - t[:-lag]
        dv = v[lag:] - v[:-lag]
        ok = (dt <= max_window_s + eps) & (dv > 0)
        if not np.any(ok):
            continue
        vals = np.zeros_like(dt)
        vals[ok] = dt[ok] * (dv[ok] / dt[ok]) ** 2.5
        k = int(np.argmax(vals))
        if vals[k] > best:
            best, bi, bj = float(vals[k]), k, k + lag
    return HicResult(best, float(t[bi]), float(t[bj]))


def hic_brute_force(t, a_g, max_window_s: float = 0.015) -> HicResult:
    """Reference O(n^2 * w) implementation: integrates every window directly. For tests only."""
    t = np.asarray(t, dtype=float)
    a = np.asarray(a_g, dtype=float)
    best, b1, b2 = 0.0, float(t[0]), float(t[0])
    for i in range(len(t)):
        for j in range(i + 1, len(t)):
            dt = t[j] - t[i]
            if dt > max_window_s + 1e-12:
                break
            integral = float(_trapz(a[i:j + 1], t[i:j + 1]))
            if integral <= 0:
                continue
            val = dt * (integral / dt) ** 2.5
            if val > best:
                best, b1, b2 = val, float(t[i]), float(t[j])
    return HicResult(best, b1, b2)


def gsi(t, a_g) -> float:
    """Gadd Severity Index: integral of a^2.5 dt over the pulse."""
    a = np.clip(np.asarray(a_g, dtype=float), 0.0, None)
    return float(_trapz(a ** 2.5, np.asarray(t, dtype=float)))


def bric(omega_max_xyz, critical=BRIC_CRITICAL_CSDM) -> float:
    """BrIC from the per-axis peak |angular velocity| (rad/s), head anatomical axes."""
    w = np.abs(np.asarray(omega_max_xyz, dtype=float))
    c = np.asarray(critical, dtype=float)
    return float(np.sqrt(np.sum((w / c) ** 2)))


def bric_from_series(omega_xyz, critical=BRIC_CRITICAL_CSDM) -> tuple[float, np.ndarray]:
    """BrIC from an (n, 3) angular-velocity series. Returns (BrIC, per-axis peak |omega|)."""
    w = np.asarray(omega_xyz, dtype=float).reshape(-1, 3)
    peaks = np.max(np.abs(w), axis=0) if w.size else np.zeros(3)
    return bric(peaks, critical), peaks


def hic_risk(hic15: float) -> dict:
    """Probability of AIS >= n head injury from HIC15 (NHTSA curves, approximate)."""
    out = {}
    for key, (alpha, beta) in HIC_RISK_COEFFS.items():
        if hic15 <= 1e-6:
            out[key] = 0.0
            continue
        z = alpha + 200.0 / hic15 - beta * hic15
        out[key] = float(1.0 / (1.0 + math.exp(min(z, 700.0))))
    return out


def cfc_coefficients(fs: float, cfc: float):
    """SAE J211-1 (Appendix C) 2-pole Butterworth coefficients for a channel frequency class.

    Returns (b, a) for scipy.signal.lfilter/filtfilt, or None if the CFC cannot be realised at
    this sample rate (the design needs 2.0775 * CFC < fs / 2).
    """
    T = 1.0 / fs
    wd = 2.0 * math.pi * cfc * 2.0775
    if wd * T / 2.0 >= math.pi / 2.0 * 0.999:
        return None
    wa = math.sin(wd * T / 2.0) / math.cos(wd * T / 2.0)
    den = 1.0 + math.sqrt(2.0) * wa + wa ** 2
    a0 = wa ** 2 / den
    a1, a2 = 2.0 * a0, a0
    b1 = -2.0 * (wa ** 2 - 1.0) / den
    b2 = (-1.0 + math.sqrt(2.0) * wa - wa ** 2) / den
    return np.array([a0, a1, a2]), np.array([1.0, -b1, -b2])


def cfc_filter(x, fs: float, cfc: float, axis: int = 0) -> np.ndarray:
    """Zero-phase (forward + backward) SAE J211 CFC filter. Returns x unchanged if not realisable."""
    x = np.asarray(x, dtype=float)
    coeffs = cfc_coefficients(fs, cfc)
    if coeffs is None or x.shape[axis] < 10:
        return x.copy()
    b, a = coeffs
    padlen = min(3 * max(len(a), len(b)), x.shape[axis] - 1)
    return filtfilt(b, a, x, axis=axis, padlen=padlen)


def angular_acceleration(omega_xyz, fs: float, window_s: float = 0.007) -> np.ndarray:
    """Angular acceleration (rad/s^2) by Savitzky-Golay differentiation of angular velocity."""
    w = np.asarray(omega_xyz, dtype=float)
    n = w.shape[0]
    win = max(5, int(round(window_s * fs)) | 1)
    if n < win:
        if n < 3:
            return np.zeros_like(w)
        return np.gradient(w, 1.0 / fs, axis=0)
    return savgol_filter(w, win, polyorder=2, deriv=1, delta=1.0 / fs, axis=0)


@dataclass
class PulseShape:
    i_peak: int
    peak: float
    t_peak: float
    t_onset: float      # crossing of `onset_frac * peak` before the peak (interpolated)
    t_end: float        # crossing after the peak
    fwhm_s: float
    duration_s: float   # half-sine-equivalent duration estimate


def pulse_shape(t, a, onset_frac: float = 0.1, search_s: float = 0.08) -> PulseShape:
    """Locate the main pulse in a resultant-acceleration window and estimate its duration.

    For a half-sine of length T, the width above 10 % of peak is 0.936 T and the FWHM is T/1.5;
    the reported duration averages the two half-sine-equivalent estimates.
    """
    t = np.asarray(t, dtype=float)
    a = np.asarray(a, dtype=float)
    i_pk = int(np.argmax(a))
    pk = float(a[i_pk])

    def crossing(level, direction):
        i = i_pk
        lim_t = search_s
        if direction < 0:
            while i > 0 and a[i] > level and t[i_pk] - t[i] < lim_t:
                i -= 1
            if a[i] > level:
                return float(t[i])
            # interpolate between i (below) and i+1 (above)
            j = min(i + 1, len(a) - 1)
            if a[j] == a[i]:
                return float(t[i])
            return float(t[i] + (level - a[i]) * (t[j] - t[i]) / (a[j] - a[i]))
        while i < len(a) - 1 and a[i] > level and t[i] - t[i_pk] < lim_t:
            i += 1
        if a[i] > level:
            return float(t[i])
        j = max(i - 1, 0)
        if a[j] == a[i]:
            return float(t[i])
        return float(t[j] + (a[j] - level) * (t[i] - t[j]) / (a[j] - a[i]))

    t_on = crossing(onset_frac * pk, -1)
    t_end = crossing(onset_frac * pk, +1)
    t_h1 = crossing(0.5 * pk, -1)
    t_h2 = crossing(0.5 * pk, +1)
    fwhm = max(t_h2 - t_h1, 0.0)
    w10 = max(t_end - t_on, 0.0)
    duration = 0.5 * (fwhm * 1.5 + w10 / (1.0 - 2.0 * math.asin(onset_frac) / math.pi))
    return PulseShape(i_pk, pk, float(t[i_pk]), t_on, t_end, fwhm, duration)


def half_sine(t, amplitude: float, duration: float, t0: float = 0.0) -> np.ndarray:
    """a(t) = A sin(pi (t - t0) / T) on [t0, t0 + T], zero elsewhere."""
    t = np.asarray(t, dtype=float)
    tau = t - t0
    out = amplitude * np.sin(np.pi * tau / duration)
    out[(tau < 0) | (tau > duration)] = 0.0
    return out
