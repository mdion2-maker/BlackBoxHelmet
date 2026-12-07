"""Error-state EKF for head orientation from a helmet IMU. Pure numpy: no ROS, no simulator.

State (nominal):  q = [w, x, y, z] head -> world (ENU), b = gyro bias (rad/s, head frame)
Error state:      dx = [dtheta, db] (6,), LOCAL perturbation:
                  q_true = q (x) Exp(dtheta),  b_true = b + db
Predict:          every gyro sample (1 kHz)
Update:           accelerometer = gravity direction, gated so impacts / free fall / braking are skipped
Accelerometer:    SPECIFIC FORCE in the head frame (reads ~[0, 0, +9.81] upright and still)

The math functions below are written as plain functions (no state) so they can be unit-tested;
EkfRunner holds the state and the sample-by-sample logic shared by the ROS node and the offline
evaluation tool.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np

from .quat import quat_Exp, quat_from_euler, quat_mul, quat_to_R, skew

G = 9.80665
G_WORLD = np.array([0.0, 0.0, G])   # what a still accelerometer measures, in WORLD frame (ENU)

# Sensor model (sim defaults: helmet_sim/sensor_models.py GyroConfig / AccelConfig)
GYRO_NOISE_RAD_S = 0.002   # gyro white noise std PER SAMPLE at 1 kHz
GYRO_BIAS0_RAD_S = 0.01    # std of the initial gyro bias, per axis (no calibration)
GYRO_BIAS_RW = 5e-4        # gyro bias random-walk density, rad/s/sqrt(s)
ACCEL_NOISE_MPS2 = 0.003 * G   # accel white noise std PER SAMPLE

# Tuning
ACCEL_MOTION_MPS2 = 0.05   # unmodelled head motion added to R (independent sources add in variance)
GATE_THRESHOLD_G = 0.1     # skip accel updates when | |a| - 1 g | exceeds this (g)


# =========================================================================== predict (step 1)

def propagate_nominal(q, b, omega_m, dt):
    """Advance the nominal state one sample: body-frame increment on the right, bias unchanged."""
    q_new = quat_mul(q, quat_Exp((omega_m - b) * dt))
    return q_new / np.linalg.norm(q_new), b


def error_state_F(q, b, omega_m, dt):
    """6x6 discrete error-state transition: dx_k = F dx_{k-1} (+ noise)."""
    F_tt = quat_to_R(quat_Exp((omega_m - b) * dt)).T
    F_tb = -np.eye(3) * dt
    F_bt = np.zeros((3, 3))
    F_bb = np.eye(3)
    F = np.block([[F_tt, F_tb], [F_bt, F_bb]])
    return F


def process_noise_Q(dt, gyro_noise=GYRO_NOISE_RAD_S, gyro_bias_rw=GYRO_BIAS_RW):
    """6x6 discrete process noise covariance for dx (per-sample gyro std; bias RW density)."""
    Q_tt = (gyro_noise * dt) ** 2 * np.eye(3)
    Q_bb = (gyro_bias_rw ** 2) * dt * np.eye(3)
    Q_tb = np.zeros((3, 3))
    Q_bt = np.zeros((3, 3))
    Q = np.block([[Q_tt, Q_tb], [Q_bt, Q_bb]])
    return Q


# =========================================================================== accel update (step 2)

def tilt_from_accel(a):
    """Roll, pitch (rad) from a still accelerometer sample (ZYX convention, pitch + = nose down)."""
    ax, ay, az = a
    roll = math.atan2(ay, az)
    pitch = math.atan2(-ax, math.sqrt(ay ** 2 + az ** 2))
    return roll, pitch


def accel_h(q):
    """Predicted accelerometer reading (3,) for orientation q, assuming no linear acceleration."""
    R = quat_to_R(q)
    return R.T @ G_WORLD


def accel_H(q):
    """3x6 Jacobian d h / d dx at q. Columns 0-2: dtheta ([h]x), columns 3-5: db (zero)."""
    H = np.zeros((3, 6))
    H[:, :3] = skew(accel_h(q))
    return H


def accel_R(noise=ACCEL_NOISE_MPS2, motion=ACCEL_MOTION_MPS2):
    """3x3 measurement noise covariance for one accelerometer sample."""
    R = (noise ** 2 + motion ** 2) * np.eye(3)
    return R


def ekf_update(q, b, P, z, h, H, R):
    """Generic EKF update + injection into the nominal state. Return (q_new, b_new, P_new)."""
    y = z - h
    S = H @ P @ H.T + R
    K = np.linalg.solve(S, H @ P).T
    dx = K @ y
    dtheta, db = dx[:3], dx[3:]
    q_new = quat_mul(q, quat_Exp(dtheta))
    b_new = b + db
    P_new = (np.eye(6) - K @ H) @ P
    P_new = 0.5 * (P_new + P_new.T)
    return q_new / np.linalg.norm(q_new), b_new, P_new


# =========================================================================== gating (step 4)

def accel_gate(a, threshold_g=GATE_THRESHOLD_G):
    """True if this accel sample (m/s^2) is close enough to 1 g to be treated as gravity."""
    return abs(np.linalg.norm(a) / G - 1.0) < threshold_g


# =========================================================================== runner

@dataclass
class EkfParams:
    gyro_noise_rad_s: float = GYRO_NOISE_RAD_S
    gyro_bias_rw: float = GYRO_BIAS_RW
    accel_noise_mps2: float = ACCEL_NOISE_MPS2
    accel_motion_mps2: float = ACCEL_MOTION_MPS2
    gate_threshold_g: float = GATE_THRESHOLD_G
    accel_every: int = 10                  # accel update every N gyro samples (1 kHz -> 100 Hz)
    mode: str = "gate"                     # "gate" | "nogate" | "dr" (gyro only)
    accel_bias: np.ndarray = field(default_factory=lambda: np.zeros(3))   # from set-down cal
    gyro_bias0: np.ndarray = field(default_factory=lambda: np.zeros(3))   # from set-down cal
    gyro_bias0_std: float = GYRO_BIAS0_RAD_S   # 1e-3 after calibration
    init_samples: int = 200                # gate-accepted accel samples averaged for initial tilt
    init_tilt_std_deg: float = 2.0
    init_yaw_deg: float = 0.0              # no magnetometer: world yaw = rider's initial heading
    max_dt: float = 0.05                   # larger gaps are reported (dropped messages)
    max_backjump: float = 0.5              # time going back more than this = restart: re-initialise


class EkfRunner:
    """Sample-by-sample driver shared by the ROS node and evaluate_ekf.py.

        r = EkfRunner(EkfParams(...))
        for each IMU sample:  status = r.step(t, gyro, accel)
        r.q, r.b, r.P, r.linear_accel(), r.gated
    """

    def __init__(self, params: EkfParams | None = None):
        self.p = params or EkfParams()
        self.q = self.b = self.P = None
        self.t_last = None
        self.k = 0
        self.gated = False
        self.n_gaps = 0
        self._a_last = None
        self._init_buf = []
        self.n_resets = 0

    def reset(self):
        """Forget the state and re-initialise from the next still accel samples (keeps params,
        so the calibration is kept)."""
        self.q = self.b = self.P = None
        self.t_last = None
        self.k = 0
        self.gated = False
        self._init_buf = []
        self.n_resets += 1

    @property
    def initialized(self) -> bool:
        return self.q is not None

    def initial_P(self):
        s = math.radians(self.p.init_tilt_std_deg)
        return np.diag([s ** 2, s ** 2, 1e-6] + [self.p.gyro_bias0_std ** 2] * 3)

    def initialize(self, q0, t):
        """Start the filter at orientation q0 (also used by evaluate_ekf.py to start from truth)."""
        self.q = np.asarray(q0, float) / np.linalg.norm(q0)
        self.b = np.asarray(self.p.gyro_bias0, float).copy()
        self.P = self.initial_P()
        self.t_last = t
        self.k = 0

    def _try_initialize(self, t, a_cal):
        if accel_gate(a_cal, self.p.gate_threshold_g):
            self._init_buf.append(a_cal)
        if len(self._init_buf) >= self.p.init_samples:
            roll, pitch = tilt_from_accel(np.mean(self._init_buf, axis=0))
            self.initialize(quat_from_euler(roll, pitch, math.radians(self.p.init_yaw_deg)), t)
            self._init_buf = []

    def step(self, t, gyro, accel):
        """Process one IMU sample (t in s, gyro rad/s, accel m/s^2, both head frame)."""
        gyro = np.asarray(gyro, float)
        a_cal = np.asarray(accel, float) - self.p.accel_bias
        self._a_last = a_cal
        if not self.initialized:
            self._try_initialize(t, a_cal)
            return
        dt = t - self.t_last
        if dt < -self.p.max_backjump:       # time jumped back: sim restarted / bag looped
            self.reset()
            self._try_initialize(t, a_cal)
            return
        if dt <= 0.0:                       # duplicate / out-of-order sample
            return
        if dt > self.p.max_dt:
            self.n_gaps += 1
        F = error_state_F(self.q, self.b, gyro, dt)
        self.P = F @ self.P @ F.T + process_noise_Q(dt, self.p.gyro_noise_rad_s, self.p.gyro_bias_rw)
        self.P = 0.5 * (self.P + self.P.T)
        self.q, self.b = propagate_nominal(self.q, self.b, gyro, dt)
        self.t_last = t
        self.k += 1
        if self.p.mode != "dr" and self.k % self.p.accel_every == 0:
            use = self.p.mode == "nogate" or accel_gate(a_cal, self.p.gate_threshold_g)
            self.gated = not use
            if use:
                self.q, self.b, self.P = ekf_update(
                    self.q, self.b, self.P, a_cal, accel_h(self.q), accel_H(self.q),
                    accel_R(self.p.accel_noise_mps2, self.p.accel_motion_mps2))

    @property
    def accel_cal(self):
        """Latest calibrated accelerometer sample (m/s^2, head frame)."""
        return self._a_last

    def linear_accel(self):
        """Gravity-removed acceleration in the head frame (m/s^2) for the latest sample."""
        return self._a_last - accel_h(self.q)
