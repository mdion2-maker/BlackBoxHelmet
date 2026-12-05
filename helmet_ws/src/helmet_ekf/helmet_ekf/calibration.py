"""Pre-ride two-pose set-down calibration.

Procedure: the rider sets the helmet crown-down on a surface (pose A) for ~2 s, then spins it
180 deg about its own vertical axis on the same spot (pose B) for ~2 s. The surface tilt is fixed
in the world, so in the sensor frame its horizontal leakage flips sign between A and B while the
accelerometer bias doesn't: averaging A and B cancels the tilt. The gyro is still, so its mean is
its bias.
"""
from __future__ import annotations

import math

import numpy as np

from .ekf import ACCEL_NOISE_MPS2, G_WORLD, GYRO_NOISE_RAD_S
from .quat import quat_Exp, quat_from_euler, quat_mul, quat_to_R

SETDOWN_S = 2.0
Q_SETDOWN = quat_from_euler(math.pi, 0.0, 0.0)          # nominal crown-down pose (head z down)
A_EXPECTED_SETDOWN = quat_to_R(Q_SETDOWN).T @ G_WORLD   # = [0, 0, -g] on a level surface


def setdown_calibration(acc_A, acc_B, gyro_samples, a_expected=A_EXPECTED_SETDOWN):
    """Estimate (accel_bias, gyro_bias), each (3,), from the two set-down poses."""
    accel_bias = 0.5 * (np.mean(acc_A, axis=0) + np.mean(acc_B, axis=0)) - a_expected
    gyro_bias = np.mean(gyro_samples, axis=0)
    return accel_bias, gyro_bias


def simulate_setdown(sensor_meta, gyro_bias0, rng, surface_tilt_std_deg=1.0, fs=1000.0):
    """SIM ONLY: synthesise set-down readings with one run's sensor imperfections
    (sensor_meta from helmet_sim: accel bias_mps2 / scale). Returns acc_A, acc_B, gyro, tilt_deg."""
    n = int(SETDOWN_S * fs)
    tilt = np.radians(rng.normal(0.0, surface_tilt_std_deg, 3)) * np.array([1, 1, 0])
    q_surf = quat_Exp(tilt)
    a_bias = np.array(sensor_meta["accel"]["bias_mps2"], float)
    a_scale = np.array(sensor_meta["accel"]["scale"], float)
    acc = []
    for spin in (0.0, math.pi):
        q_true = quat_mul(quat_mul(q_surf, Q_SETDOWN), quat_from_euler(0, 0, spin))
        f_true = quat_to_R(q_true).T @ G_WORLD
        acc.append(f_true * a_scale + a_bias + rng.normal(0, ACCEL_NOISE_MPS2, (n, 3)))
    gyr = np.asarray(gyro_bias0, float) + rng.normal(0, GYRO_NOISE_RAD_S, (2 * n, 3))
    return acc[0], acc[1], gyr, float(np.degrees(np.linalg.norm(tilt)))
