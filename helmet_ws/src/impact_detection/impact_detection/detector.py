"""Streaming impact detector. Pure Python (numpy/scipy), no ROS imports.

Feed samples with on_imu / on_high_g / on_fsr (any order, timestamps in seconds). on_imu returns a
list of event dicts: a 'preliminary' event shortly after the first pulse ends (low latency, for the
EMS alert) and a 'final' event once the post-impact window has been captured.

Pipeline per IMU sample:
  1. gravity tracker: gyro-propagated gravity vector, corrected toward the accelerometer only when
     |a| ~ 1 g, so it coasts through impacts and free fall (no dependency on the EKF);
  2. trigger signal s = |a - g_est| (gravity-free linear-accel magnitude, g);
  3. trigger when s >= max(floor, mean + k*std of s over a baseline window that ends `guard` before);
  4. hits inside the capture window merge into one event; the window is pre + hits + post;
  5. metrics, false-impact checks and severity at finalisation.
"""
from __future__ import annotations

import math
from dataclasses import asdict, dataclass, field

import numpy as np

from . import metrics as M
from .severity import SeverityThresholds, classify

G0 = M.G0


@dataclass
class DetectorConfig:
    sample_rate_hz: float = 1000.0
    # capture
    pre_s: float = 2.0
    post_s: float = 2.0
    max_event_s: float = 10.0
    # trigger
    floor_g: float = 10.0
    k_sigma: float = 6.0
    baseline_window_s: float = 1.0
    baseline_guard_s: float = 0.05
    release_frac: float = 0.5        # pulse ends when s < release_frac * trigger threshold ...
    rearm_s: float = 0.03            # ... for this long; a later crossing is a new hit
    prelim_delay_s: float = 0.05
    final_delay_s: float = 0.05
    aux_wait_s: float = 0.5          # max wait for high-g / FSR to catch up with the IMU stream
    # gravity tracker
    gravity_tau_s: float = 0.5
    gravity_gate_g: float = 0.15
    # sensors
    lowg_range_g: float = 16.0
    highg_range_g: float = 200.0
    gyro_range_rad_s: float = 69.8   # 4000 dps
    saturation_frac: float = 0.98
    imu_lever_arm_m: tuple = (0.0, 0.0, 0.0)  # IMU position relative to head CG, head frame
    gyro_cfc: float = 180.0          # SAE J211 class for angular velocity
    # false-impact rejection
    min_pulse_ms: float = 3.0       # 1 kHz cannot resolve shorter pulses; helmeted hits are >= ~5 ms
    max_pulse_ms: float = 60.0
    freefall_g: float = 0.35
    freefall_min_s: float = 0.10
    freefall_search_s: float = 1.5
    freefall_max_gap_s: float = 0.10
    wear_window_s: float = 1.0
    worn_min_force_n: float = 1.0
    reject_unworn: bool = True
    reject_freefall_if_worn_unknown: bool = True
    reject_freefall_if_worn: bool = False  # a worn helmet in free fall is a person falling
    # wear unknown (FSR failed): free fall rejects only an "empty shell" pulse this short; a head
    # inside the liner gives >= ~6 ms, so riders falling are still reported
    freefall_unknown_max_pulse_ms: float = 5.0
    fsr_contact_n: float = 20.0
    # metrics
    hic_window_s: float = 0.015
    bric_critical: tuple = M.BRIC_CRITICAL_CSDM
    severity: dict = field(default_factory=dict)

    @classmethod
    def from_dict(cls, d: dict | None) -> "DetectorConfig":
        d = dict(d or {})
        kw = {}
        for k, f in cls.__dataclass_fields__.items():
            if k in d:
                v = d[k]
                if isinstance(f.default, tuple):
                    v = tuple(float(x) for x in v)
                elif isinstance(f.default, bool):
                    v = bool(v)
                elif isinstance(f.default, float):
                    v = float(v)
                kw[k] = v
        return cls(**kw)


class TimeRing:
    """Fixed-capacity ring buffer of timestamped vectors (chronological pushes)."""

    def __init__(self, capacity: int, dim: int):
        self.cap = int(capacity)
        self.dim = dim
        self.t = np.zeros(self.cap)
        self.x = np.zeros((self.cap, dim))
        self.i = 0
        self.n = 0

    def push(self, t: float, x) -> None:
        self.t[self.i] = t
        self.x[self.i] = x
        self.i = (self.i + 1) % self.cap
        self.n = min(self.n + 1, self.cap)

    @property
    def last_t(self) -> float:
        return float(self.t[(self.i - 1) % self.cap]) if self.n else -math.inf

    def _ordered(self):
        if self.n < self.cap:
            return self.t[:self.n], self.x[:self.n]
        idx = np.r_[self.i:self.cap, 0:self.i]
        return self.t[idx], self.x[idx]

    def window(self, t0: float, t1: float):
        t, x = self._ordered()
        m = (t >= t0) & (t <= t1)
        return t[m].copy(), x[m].copy()


@dataclass
class _Hit:
    t_trigger: float
    t_last_above: float
    peak_s: float
    t_peak_s: float
    ended: bool = False


@dataclass
class _Event:
    event_id: int
    t_start: float
    threshold: float
    base_mean: float
    base_std: float
    hits: list
    end_time: float
    prelim_sent: bool = False


# imu ring columns
_A, _W, _GE, _S = slice(0, 3), slice(3, 6), slice(6, 9), 9


class ImpactDetector:
    def __init__(self, cfg: DetectorConfig | None = None):
        self.cfg = cfg or DetectorConfig()
        c = self.cfg
        self.sev_th = SeverityThresholds.from_dict(c.severity)
        cap = int((c.pre_s + c.max_event_s + c.post_s + c.freefall_search_s + 2.0) * c.sample_rate_hz)
        self.imu = TimeRing(cap, 10)
        self.hig = TimeRing(cap, 3)
        self.fsr: TimeRing | None = None
        self._fsr_cap = cap
        self.ekf = TimeRing(cap, 3)
        self._g = [0.0, 0.0, 1.0]
        self._g_init = False
        self._t_prev = None
        self._t_first = None
        self.event: _Event | None = None
        self._next_id = 1
        self.lever = np.asarray(c.imu_lever_arm_m, dtype=float)

    # ------------------------------------------------------------------ inputs
    def on_high_g(self, t: float, acc_mps2) -> None:
        self.hig.push(t, np.asarray(acc_mps2, dtype=float) / G0)

    def on_fsr(self, t: float, forces) -> None:
        f = np.asarray(forces, dtype=float).ravel()
        if self.fsr is None or self.fsr.dim != f.size:
            self.fsr = TimeRing(self._fsr_cap, f.size)
        self.fsr.push(t, f)

    def on_ekf_linear_accel(self, t: float, acc_mps2) -> None:
        self.ekf.push(t, np.asarray(acc_mps2, dtype=float) / G0)

    def on_imu(self, t: float, acc_mps2, gyro_rad_s) -> list:
        c = self.cfg
        ax, ay, az = (float(acc_mps2[0]) / G0, float(acc_mps2[1]) / G0, float(acc_mps2[2]) / G0)
        wx, wy, wz = float(gyro_rad_s[0]), float(gyro_rad_s[1]), float(gyro_rad_s[2])
        if self._t_first is None:
            self._t_first = t
        dt = 1.0 / c.sample_rate_hz if self._t_prev is None else max(t - self._t_prev, 0.0)
        self._t_prev = t
        self._update_gravity(ax, ay, az, wx, wy, wz, dt)
        gx, gy, gz = self._g
        s = math.sqrt((ax - gx) ** 2 + (ay - gy) ** 2 + (az - gz) ** 2)
        self.imu.push(t, (ax, ay, az, wx, wy, wz, gx, gy, gz, s))

        out = []
        ev = self.event
        if ev is None:
            if s >= c.floor_g:
                thr, mu, sd = self._threshold(t)
                if s >= thr:
                    self.event = _Event(self._next_id, t, thr, mu, sd,
                                        [_Hit(t, t, s, t)], t + c.post_s)
                    self._next_id += 1
        else:
            out.extend(self._update_event(ev, t, s))
        return out

    def flush(self) -> list:
        """Finalise any open event with the data received so far (end of stream)."""
        if self.event is None:
            return []
        ev, self.event = self.event, None
        for h in ev.hits:
            h.ended = True
        return [self._build(ev, final=True)]

    # ------------------------------------------------------------------ internals
    def _update_gravity(self, ax, ay, az, wx, wy, wz, dt):
        g = self._g
        if not self._g_init:
            n = math.sqrt(ax * ax + ay * ay + az * az)
            if abs(n - 1.0) < 0.3:
                self._g = [ax / n, ay / n, az / n]
                self._g_init = True
            return
        # body-frame view of a world-fixed vector: dg/dt = -w x g
        cx = wy * g[2] - wz * g[1]
        cy = wz * g[0] - wx * g[2]
        cz = wx * g[1] - wy * g[0]
        g0, g1, g2 = g[0] - cx * dt, g[1] - cy * dt, g[2] - cz * dt
        n = math.sqrt(ax * ax + ay * ay + az * az)
        if abs(n - 1.0) < self.cfg.gravity_gate_g and self.event is None:
            k = min(dt / self.cfg.gravity_tau_s, 1.0)
            g0 += k * (ax - g0)
            g1 += k * (ay - g1)
            g2 += k * (az - g2)
        m = math.sqrt(g0 * g0 + g1 * g1 + g2 * g2) or 1.0
        self._g = [g0 / m, g1 / m, g2 / m]

    def _threshold(self, t):
        c = self.cfg
        t1 = t - c.baseline_guard_s
        _, x = self.imu.window(t1 - c.baseline_window_s, t1)
        if x.shape[0] < 20:
            return c.floor_g, float("nan"), float("nan")
        s = x[:, _S]
        mu, sd = float(np.mean(s)), float(np.std(s))
        return max(c.floor_g, mu + c.k_sigma * sd), mu, sd

    def _update_event(self, ev: _Event, t: float, s: float) -> list:
        c = self.cfg
        out = []
        h = ev.hits[-1]
        release = c.release_frac * ev.threshold
        if not h.ended:
            if s >= release:
                h.t_last_above = t
                if s > h.peak_s:
                    h.peak_s, h.t_peak_s = s, t
            elif t - h.t_last_above >= c.rearm_s:
                h.ended = True
                ev.end_time = max(ev.end_time, h.t_last_above + c.post_s)
        elif s >= ev.threshold:
            if t - ev.t_start > c.max_event_s - c.post_s:
                # event too long: close it and start a new one with this hit
                out.append(self._finalise(ev))
                self.event = _Event(self._next_id, t, ev.threshold, ev.base_mean, ev.base_std,
                                    [_Hit(t, t, s, t)], t + c.post_s)
                self._next_id += 1
                return out
            ev.hits.append(_Hit(t, t, s, t))
            ev.end_time = max(ev.end_time, t + c.post_s)

        h0_end = ev.hits[0].t_last_above + c.prelim_delay_s
        if not ev.prelim_sent and ev.hits[0].ended and t >= h0_end and self._aux_ready(h0_end, t):
            ev.prelim_sent = True
            out.append(self._build(ev, final=False))
        if all(x.ended for x in ev.hits) and t >= ev.end_time + c.final_delay_s \
                and self._aux_ready(ev.end_time, t):
            out.append(self._finalise(ev))
        return out

    def _aux_ready(self, t_needed: float, now: float) -> bool:
        """Separate topics can arrive out of order (ROS executors, bag playback): wait until the
        high-g and FSR streams have reached t_needed, unless they lag by more than aux_wait_s."""
        if now - t_needed > self.cfg.aux_wait_s:
            return True
        for ring in (self.hig, self.fsr):
            if ring is not None and ring.n and ring.last_t < t_needed:
                return False
        return True

    def _finalise(self, ev: _Event) -> dict:
        self.event = None
        return self._build(ev, final=True)

    # ------------------------------------------------------------------ metrics
    def _hit_metrics(self, h: _Hit) -> dict:
        c = self.cfg
        fs = c.sample_rate_hz
        t0, t1 = h.t_trigger - 0.05, h.t_last_above + 0.05
        tw, x = self.imu.window(t0 - 0.2, t1 + 0.2)   # padded for the gyro filter
        if tw.size < 3:
            return {}
        a_low, w_raw, g_est = x[:, _A], x[:, _W], x[:, _GE]
        w_f = M.cfc_filter(w_raw, fs, c.gyro_cfc) if c.gyro_cfc > 0 else w_raw
        alpha = M.angular_acceleration(w_f, fs)
        core = (tw >= t0) & (tw <= t1)

        lowg_sat = bool(np.any(np.abs(a_low[core]) >= c.saturation_frac * c.lowg_range_g))
        used_high_g = False
        highg_sat = False
        a_meas = a_low
        a_high = None
        th, xh = self.hig.window(t0 - 0.2, t1 + 0.2)
        n_core = int(np.count_nonzero(core))
        highg_cover = np.count_nonzero((th >= t0) & (th <= t1)) / max(n_core, 1)
        if th.size >= 3 and highg_cover >= 0.8:
            a_high = np.column_stack([np.interp(tw, th, xh[:, k]) for k in range(3)])
            highg_sat = bool(np.any(np.abs(a_high[core]) >= c.saturation_frac * c.highg_range_g))
        if lowg_sat and a_high is not None:
            a_meas = a_high
            used_high_g = True
        lin_low = np.linalg.norm(a_low[core] - g_est[core], axis=1)
        lowg_peak = float(lin_low.max())
        highg_peak = float("nan")
        agree = float("nan")  # high-g reading where the low-g one is saturated / peaks, relative
        if a_high is not None:
            lin_high = np.linalg.norm(a_high[core] - g_est[core], axis=1)
            highg_peak = float(lin_high.max())
            sat = np.any(np.abs(a_low[core]) >= c.saturation_frac * c.lowg_range_g, axis=1)
            if np.any(sat):
                agree = float(np.median(np.linalg.norm(a_high[core][sat], axis=1)) / c.lowg_range_g)
            else:
                k = int(np.argmax(lin_low))
                near = lin_high[max(k - 1, 0):k + 2]
                agree = float(near.max() / max(lowg_peak, 1e-9))
        a_lin = a_meas - g_est
        if np.any(self.lever):
            r = self.lever
            # rigid-body transfer to head CG: a_cg = a_imu - alpha x r - w x (w x r), g units
            a_lin = a_lin - (np.cross(alpha, r) + np.cross(w_f, np.cross(w_f, r))) / G0

        tc, ac = tw[core], np.linalg.norm(a_lin[core], axis=1)
        if tc.size < 2:
            return {}
        ps = M.pulse_shape(tc, ac)
        hr = M.hic(tc, ac, c.hic_window_s)
        gm = (tc >= ps.t_onset) & (tc <= ps.t_end)
        gsi_val = M.gsi(tc[gm], ac[gm]) if np.count_nonzero(gm) >= 2 else 0.0

        rot = (tw >= t0) & (tw <= t1 + 0.05)
        bric_val, w_peaks = M.bric_from_series(w_f[rot], c.bric_critical)
        w_mag = np.linalg.norm(w_f[rot], axis=1)
        al_mag = np.linalg.norm(alpha[rot], axis=1)
        gyro_sat = bool(np.any(np.abs(w_raw[rot]) >= c.saturation_frac * c.gyro_range_rad_s))
        i_pk = int(np.argmax(ac))
        d = a_lin[core][i_pk]
        dn = float(np.linalg.norm(d)) or 1.0
        return dict(
            t_trigger=h.t_trigger, t_onset=ps.t_onset, t_peak=ps.t_peak, t_end=ps.t_end,
            duration_s=ps.duration_s, fwhm_s=ps.fwhm_s,
            peak_linear_accel_g=ps.peak, hic15=hr.hic, hic15_t1=hr.t1, hic15_t2=hr.t2, gsi=gsi_val,
            peak_angular_velocity=float(w_mag.max()) if w_mag.size else 0.0,
            peak_angular_accel=float(al_mag.max()) if al_mag.size else 0.0,
            omega_peaks=w_peaks.tolist(), bric=bric_val,
            direction=(d / dn).tolist(),
            used_high_g=used_high_g, lowg_saturated=lowg_sat, highg_saturated=highg_sat,
            gyro_saturated=gyro_sat, lowg_peak_g=lowg_peak, highg_peak_g=highg_peak,
            highg_missing=bool(self.hig.n and a_high is None), channel_agreement=agree,
        )

    def _pre_impact_checks(self, t_on: float) -> dict:
        c = self.cfg
        # free fall: longest run of |a| < freefall_g ending within freefall_max_gap_s of onset
        tw, x = self.imu.window(t_on - c.freefall_search_s, t_on)
        ff_s = 0.0
        if tw.size > 2:
            low = np.linalg.norm(x[:, _A], axis=1) < c.freefall_g
            # walk back from onset, skipping at most freefall_max_gap_s of non-free-fall samples
            i = tw.size - 1
            while i >= 0 and not low[i] and t_on - tw[i] <= c.freefall_max_gap_s:
                i -= 1
            if i >= 0 and low[i]:
                j = i
                while j > 0 and low[j - 1]:
                    j -= 1
                ff_s = float(tw[i] - tw[j])
        free_fall = ff_s >= c.freefall_min_s

        worn = None
        fsr_base = float("nan")
        if self.fsr is not None and self.fsr.n:
            tf, xf = self.fsr.window(t_on - c.wear_window_s, t_on - 0.02)
            if tf.size:
                # per-sensor temporal median, then sum: clipped zero-mean noise has median 0, so an
                # unworn helmet reads ~0 N however noisy the FSRs are (a sum-then-median does not)
                fsr_base = float(np.median(xf, axis=0).sum())
                worn = fsr_base >= c.worn_min_force_n
        return dict(free_fall=free_fall, free_fall_s=ff_s, worn=worn, fsr_baseline_n=fsr_base)

    def _build(self, ev: _Event, final: bool) -> dict:
        c = self.cfg
        hits = [m for m in (self._hit_metrics(h) for h in ev.hits if h.ended or final) if m]
        first_trigger = ev.hits[0].t_trigger
        if not hits:
            hits = [dict(t_trigger=first_trigger, t_onset=first_trigger, t_peak=first_trigger,
                         t_end=first_trigger, duration_s=0.0, fwhm_s=0.0, peak_linear_accel_g=0.0,
                         hic15=0.0, hic15_t1=0.0, hic15_t2=0.0, gsi=0.0, peak_angular_velocity=0.0,
                         peak_angular_accel=0.0, omega_peaks=[0, 0, 0], bric=0.0,
                         direction=[0, 0, 0], used_high_g=False, lowg_saturated=False,
                         highg_saturated=False, gyro_saturated=False, lowg_peak_g=0.0,
                         highg_peak_g=float("nan"), highg_missing=False, channel_agreement=float("nan"))]
        worst = max(hits, key=lambda m: (m["hic15"], m["peak_linear_accel_g"]))
        t_on = hits[0]["t_onset"]
        pre = self._pre_impact_checks(t_on)

        hic15 = max(m["hic15"] for m in hits)
        bric_v = max(m["bric"] for m in hits)
        peak_g = max(m["peak_linear_accel_g"] for m in hits)
        peak_alpha = max(m["peak_angular_accel"] for m in hits)
        sev = classify(hic15, bric_v, peak_g, peak_alpha, self.sev_th)

        reasons = []
        if pre["worn"] is False and c.reject_unworn:
            reasons.append("helmet_not_worn")
        if pre["free_fall"]:
            short = worst["duration_s"] * 1e3 <= c.freefall_unknown_max_pulse_ms
            if (pre["worn"] is None and c.reject_freefall_if_worn_unknown and short) or \
               (pre["worn"] is True and c.reject_freefall_if_worn):
                reasons.append("free_fall_before_impact")
        # cross-sensor consistency: an EMI/ESD spike or a stuck axis shows on one accelerometer only
        # (pointwise: high-g must read >= half of what the low-g channel claims at the same samples)
        agree = worst["channel_agreement"]
        if agree == agree and (worst["lowg_saturated"] or worst["lowg_peak_g"] >= c.floor_g) and agree < 0.5:
            reasons.append("channel_disagreement")
        if peak_g < 0.5 * c.floor_g and "channel_disagreement" not in reasons:
            reasons.append("below_floor_after_analysis")
        dur_ms = worst["duration_s"] * 1e3
        if dur_ms < c.min_pulse_ms:
            reasons.append("pulse_too_short")
        elif dur_ms > c.max_pulse_ms:
            reasons.append("pulse_too_long")
        classification = "head_impact"
        if pre["worn"] is False and pre["free_fall"]:
            classification = "dropped_helmet"
        elif pre["worn"] is False:
            classification = "unworn_impact"
        elif "channel_disagreement" in reasons or "below_floor_after_analysis" in reasons:
            classification = "sensor_glitch"
        elif "pulse_too_short" in reasons:
            classification = "transient_or_glitch"
        elif "pulse_too_long" in reasons:
            classification = "non_impact_motion"
        elif "free_fall_before_impact" in reasons:
            classification = "possible_drop"

        fsr_peak = float("nan")
        if self.fsr is not None and self.fsr.n:
            tf, xf = self.fsr.window(worst["t_onset"] - 0.01, worst["t_end"] + 0.01)
            if tf.size:
                fsr_peak = float(xf.sum(axis=1).max())
        d = np.asarray(worst["direction"])
        last_end = max(m["t_end"] for m in hits)
        return dict(
            event_id=ev.event_id, stage="final" if final else "preliminary",
            t_trigger=first_trigger, t_onset=t_on, t_peak=worst["t_peak"], t_end=last_end,
            window_start=t_on - c.pre_s, window_end=last_end + c.post_s,
            duration_s=worst["duration_s"], n_hits=len(hits),
            peak_linear_accel_g=peak_g,
            peak_angular_velocity=max(m["peak_angular_velocity"] for m in hits),
            peak_angular_accel=peak_alpha,
            hic15=hic15, hic15_t1=worst["hic15_t1"], hic15_t2=worst["hic15_t2"],
            gsi=max(m["gsi"] for m in hits), bric=bric_v,
            omega_peaks=worst["omega_peaks"],
            direction=d.tolist(), location_estimate=(-d).tolist(),
            severity=sev.level, severity_label=sev.label, severity_reasons=sev.reasons,
            injury_risk=M.hic_risk(hic15),
            lowg_peak_g=worst["lowg_peak_g"], highg_peak_g=worst["highg_peak_g"],
            channel_agreement=worst["channel_agreement"],
            used_high_g=any(m["used_high_g"] for m in hits),
            highg_missing=any(m["highg_missing"] for m in hits),
            lowg_saturated=any(m["lowg_saturated"] for m in hits),
            highg_saturated=any(m["highg_saturated"] for m in hits),
            gyro_saturated=any(m["gyro_saturated"] for m in hits),
            worn=pre["worn"], fsr_baseline_n=pre["fsr_baseline_n"],
            fsr_peak_n=fsr_peak,
            fsr_contact=bool(fsr_peak == fsr_peak and
                             fsr_peak - np.nan_to_num(pre["fsr_baseline_n"]) >= c.fsr_contact_n),
            free_fall=pre["free_fall"], free_fall_s=pre["free_fall_s"],
            rejected=bool(reasons), rejection_reasons=reasons, classification=classification,
            trigger_threshold_g=ev.threshold, baseline_mean_g=ev.base_mean, baseline_std_g=ev.base_std,
            detection_latency_s=first_trigger - t_on,
            hits=hits,
        )


def config_dict(cfg: DetectorConfig) -> dict:
    return asdict(cfg)
