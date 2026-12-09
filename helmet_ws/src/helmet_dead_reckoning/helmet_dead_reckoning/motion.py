"""Head-motion dead reckoning over one impact window. Pure numpy: no ROS, no simulator.

Mike's plan (kept): buffer every sample all the time, and when the detector's final event
arrives, slice the window out of the buffer and do the whole computation once with numpy.

Inputs, all on the IMU's 1 kHz clock unless noted:
  t        (n,)   sample times, s (sim time, from the header stamps)
  accel    (n,3)  /imu/data_raw specific force, head frame, m/s^2 (clips at +-16 g)
  high_g   (n,3)  /imu/high_g, same frame (+-200 g), used on samples where accel clips
  gyro     (n,3)  rad/s, head frame
  tq, q    (m,), (m,4)  /ekf/orientation at 100 Hz, [w, x, y, z], world <- head

Steps
  1. accel, with high_g swapped in on clipped samples (a hard hit is far above 16 g)
  2. orientation at every IMU sample (normalised lerp between the 100 Hz EKF samples)
  3. world acceleration a_w = R(q) f - g
  4. velocity. If the head is still at the end of the window (true after every crash and fall in
     the simulator: the rider ends up lying on the ground), integrate BACKWARDS from v = 0 at the
     end, after removing the small constant offset a_w shows while still. No starting speed is
     needed, and the speed at the moment of impact comes out of it.
     Otherwise integrate forwards from v = 0 at the start: the result is the motion relative to
     the head's motion just before the hit (the riding speed is unknown without GPS). That is
     not a real displacement, so displacement_m is null then and the relative one is published
     as displacement_relative_to_pre_impact_m.
  5. position = integral of velocity; displacement = p(t1) - p(t0)
  6. rotations: net = angle between q(t0) and q(t1); total = integral of |gyro| (all the
     rotation along the way, even if the head ends up facing the same way)

The world frame is the EKF's: z up, x/y horizontal with yaw relative to the rider's heading when
the EKF started (no magnetometer).
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

G = 9.80665


@dataclass
class DrConfig:
    window_after_s: float = 2.0     # window = [t_onset, t_end + this]
    pre_s: float = 0.02             # integration starts this long before t_onset (onset jitter)
    accel_range_g: float = 16.0     # low-g IMU range: samples at >= 98 % of it use high_g
    rest_check_s: float = 0.3       # "still at the end": every sample of the last this-long has
    rest_gyro_rad_s: float = 0.3    # |gyro| below this and
    rest_accel_g: float = 0.15      # |world acceleration, gravity removed| below this
    min_samples: int = 50
    min_window_s: float = 0.5       # shortest usable window when data arrive late


def _trapz_cum(y, t):
    """Cumulative trapezoid integral of y (n, k) over t (n,), starting at 0."""
    out = np.zeros_like(y)
    dt = np.diff(t)[:, None]
    out[1:] = np.cumsum(0.5 * (y[1:] + y[:-1]) * dt, axis=0)
    return out


def quat_to_R(q):
    """(n,4) [w,x,y,z] -> (n,3,3) rotation matrices (world <- head)."""
    q = np.asarray(q, float)
    w, x, y, z = q[:, 0], q[:, 1], q[:, 2], q[:, 3]
    R = np.empty((q.shape[0], 3, 3))
    R[:, 0, 0] = 1 - 2 * (y * y + z * z)
    R[:, 0, 1] = 2 * (x * y - w * z)
    R[:, 0, 2] = 2 * (x * z + w * y)
    R[:, 1, 0] = 2 * (x * y + w * z)
    R[:, 1, 1] = 1 - 2 * (x * x + z * z)
    R[:, 1, 2] = 2 * (y * z - w * x)
    R[:, 2, 0] = 2 * (x * z - w * y)
    R[:, 2, 1] = 2 * (y * z + w * x)
    R[:, 2, 2] = 1 - 2 * (x * x + y * y)
    return R


def quat_angle_deg(q0, q1):
    """Rotation angle between two unit quaternions, degrees (0..180)."""
    d = abs(float(np.dot(q0, q1)) / (np.linalg.norm(q0) * np.linalg.norm(q1)))
    return math.degrees(2.0 * math.acos(min(1.0, d)))


def interp_quat(tq, q, t):
    """Orientation at times t from samples (tq, q): normalised lerp, sign-aligned, clamped."""
    tq = np.asarray(tq, float)
    q = np.array(q, float)
    for i in range(1, len(q)):                 # same hemisphere as the previous sample
        if np.dot(q[i], q[i - 1]) < 0:
            q[i] = -q[i]
    j = np.clip(np.searchsorted(tq, t) - 1, 0, len(tq) - 2) if len(tq) > 1 else np.zeros(len(t), int)
    if len(tq) == 1:
        out = np.repeat(q[:1], len(t), axis=0)
    else:
        u = np.clip((t - tq[j]) / np.maximum(tq[j + 1] - tq[j], 1e-9), 0.0, 1.0)[:, None]
        out = (1 - u) * q[j] + u * q[j + 1]
    return out / np.linalg.norm(out, axis=1, keepdims=True)


def fuse_accel(accel, high_g, range_g=16.0):
    """Swap in the high-g sample wherever any axis of the low-g IMU is at its limit."""
    accel = np.asarray(accel, float)
    if high_g is None:
        return accel.copy(), np.zeros(len(accel), bool)
    clip = np.any(np.abs(accel) >= 0.98 * range_g * G, axis=1)
    return np.where(clip[:, None], np.asarray(high_g, float), accel), clip


def still_mask(a_w, w, c: DrConfig):
    """True on samples where the head reads at rest: little rotation and little gravity-removed
    acceleration (world frame, so a steady sideways push isn't mistaken for rest)."""
    return (np.linalg.norm(w, axis=1) < c.rest_gyro_rad_s) & \
        (np.linalg.norm(a_w, axis=1) < c.rest_accel_g * G)


def head_motion(event, t, accel, gyro, tq, q, high_g=None, cfg: DrConfig | None = None,
                source="helmet_dead_reckoning", partial_ok=False):
    """Compute the /head_motion/metrics JSON object for one final detector event (a dict with
    event_id, t_onset and t_end). Returns None if the buffers don't cover the window; with
    partial_ok, a window cut short by late data is used if it is at least min_window_s long."""
    c = cfg or DrConfig()
    t = np.asarray(t, float)
    t_on = float(event["t_onset"])
    t_end = float(event.get("t_end", t_on))
    t0, t1 = t_on, t_end + c.window_after_s
    ts = t0 - c.pre_s
    tq = np.asarray(tq, float)
    if len(tq) == 0 or len(t) == 0:
        return None
    t1_want = t1
    if partial_ok:   # under load a topic can lag: use what has arrived, and say so
        t1 = min(t1, float(t[-1]), float(tq[-1]) + 0.05)
        if t1 - t0 < c.min_window_s:
            return None
    sel = (t >= ts) & (t <= t1)
    if sel.sum() < c.min_samples or tq[0] > t0 + 0.05 or tq[-1] < t1 - 0.05:
        return None
    tw = t[sel]
    f, clip = fuse_accel(np.asarray(accel, float)[sel], None if high_g is None else np.asarray(high_g, float)[sel],
                         c.accel_range_g)
    w = np.asarray(gyro, float)[sel]
    qw = interp_quat(tq, q, tw)
    a_w = np.einsum("nij,nj->ni", quat_to_R(qw), f) - np.array([0.0, 0.0, G])

    ok = still_mask(a_w, w, c)
    rest = tw >= t1 - c.rest_check_s
    still = bool(rest.sum() >= 10 and ok[rest].all())
    offset = np.zeros(3)
    if still:
        offset = a_w[rest].mean(axis=0)          # tilt / bias residual, taken as constant
        v = _trapz_cum(a_w - offset, tw)
        v = v - v[-1]                            # v(t1) = 0: integrate back from the end
        reference = "still_at_end"
    else:
        v = _trapz_cum(a_w, tw)                  # v(ts) = 0: relative to pre-impact motion
        reference = "relative_to_pre_impact"
    p = _trapz_cum(v, tw)
    i0 = int(np.searchsorted(tw, t0))
    disp = p[-1] - p[i0]
    speed = np.linalg.norm(v, axis=1)

    q0, q1 = qw[i0], qw[-1]
    total = float(np.sum(np.linalg.norm(0.5 * (w[1:] + w[:-1]), axis=1) * np.diff(tw)))
    out = {
        "event_id": int(event["event_id"]),
        "window_s": [t0, t1],
        # moving at the end: without the starting speed (no GPS) the displacement is only relative
        # to "carrying on as before the hit", e.g. 14 m "up" for a rider who was falling. Not
        # shown as a displacement then; kept under its own name for analysis.
        "displacement_m": [float(x) for x in disp] if still else None,
        "net_rotation_deg": quat_angle_deg(q0, q1),
        "total_rotation_deg": math.degrees(total),
        "final_orientation": [float(x) for x in q1],
        "peak_speed_mps": float(speed[i0:].max()),
        "velocity_reference": reference,
        "still_at_end": still,
        "head_drop_m": float(-disp[2]) if still else None,
        "high_g_samples": int(clip.sum()),
        "samples": int(len(tw)),
        "window_complete": bool(t1 >= t1_want - 1e-6),
        "source": source,
    }
    if not still:
        out["displacement_relative_to_pre_impact_m"] = [float(x) for x in disp]
    if still:
        v_imp = float(speed[0])                  # just before contact (pre_s before onset)
        out["impact_speed_mps"] = v_imp
        out["equivalent_fall_height_m"] = v_imp ** 2 / (2 * G)
        out["gravity_residual_mps2"] = float(np.linalg.norm(offset))
    return out
