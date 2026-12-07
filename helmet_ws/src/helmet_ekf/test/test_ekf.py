"""Unit tests for the helmet EKF math (no ROS, no simulator).  Run: python3 -m pytest test/"""
import math
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from helmet_ekf.calibration import A_EXPECTED_SETDOWN, Q_SETDOWN, setdown_calibration  # noqa: E402
from helmet_ekf.ekf import (G, EkfParams, EkfRunner, accel_gate, accel_h, accel_H, accel_R,  # noqa: E402
                            ekf_update, error_state_F, process_noise_Q, propagate_nominal,
                            tilt_from_accel)
from helmet_ekf.quat import (quat_conj, quat_Exp, quat_from_euler, quat_Log, quat_mul,  # noqa: E402
                             quat_to_R, to_ros_xyzw)

Q_TEST = quat_from_euler(0.1, -0.2, 0.3)


def test_exp_log_roundtrip():
    phi = np.array([0.3, -0.2, 0.5])
    assert np.allclose(quat_Log(quat_Exp(phi)), phi)


def test_ros_quaternion_order():
    assert to_ros_xyzw(np.array([1.0, 0.0, 0.0, 0.0])) == (0.0, 0.0, 0.0, 1.0)


def test_predict_matches_constant_rate_rotation():
    w = np.array([0.0, 0.0, 1.0])          # 1 rad/s yaw for 1 s in 1000 steps
    q, b = np.array([1.0, 0, 0, 0]), np.zeros(3)
    for _ in range(1000):
        q, b = propagate_nominal(q, b, w, 1e-3)
    assert np.allclose(quat_Log(q), [0, 0, 1.0], atol=1e-9)


def test_F_is_identity_rotation_block_at_rest():
    F = error_state_F(Q_TEST, np.zeros(3), np.zeros(3), 1e-3)
    assert np.allclose(F[:3, :3], np.eye(3))
    assert np.allclose(F[:3, 3:], -1e-3 * np.eye(3))
    assert np.allclose(F[3:, :3], 0) and np.allclose(F[3:, 3:], np.eye(3))


def test_F_rotation_block_is_orthonormal_when_moving():
    F = error_state_F(Q_TEST, np.zeros(3), np.array([5.0, -3.0, 8.0]), 1e-3)
    assert np.allclose(F[:3, :3] @ F[:3, :3].T, np.eye(3))


def test_Q_units():
    Q = process_noise_Q(1e-3)
    assert Q[0, 0] == pytest.approx((0.002 * 1e-3) ** 2)       # rad^2
    assert Q[3, 3] == pytest.approx((5e-4) ** 2 * 1e-3)        # (rad/s)^2


def test_accel_h_upright_reads_plus_g():
    assert np.allclose(accel_h(np.array([1.0, 0, 0, 0])), [0, 0, G])


def test_accel_H_matches_numeric_jacobian():
    H_num = np.zeros((3, 3))
    for i in range(3):
        d = np.zeros(3)
        d[i] = 1e-6
        H_num[:, i] = (accel_h(quat_mul(Q_TEST, quat_Exp(d))) - accel_h(Q_TEST)) / 1e-6
    H = accel_H(Q_TEST)
    assert np.allclose(H[:, :3], H_num, atol=1e-4)
    assert np.allclose(H[:, 3:], 0)


def test_tilt_from_accel_inverts_accel_h():
    roll, pitch = tilt_from_accel(accel_h(quat_from_euler(0.2, -0.3, 1.0)))
    assert (roll, pitch) == pytest.approx((0.2, -0.3))


def test_update_moves_toward_measurement_and_shrinks_P():
    q_true = quat_from_euler(0.05, 0.0, 0.0)
    q, b, P = np.array([1.0, 0, 0, 0]), np.zeros(3), np.diag([1e-2] * 3 + [1e-4] * 3)
    q2, _, P2 = ekf_update(q, b, P, accel_h(q_true), accel_h(q), accel_H(q), accel_R())
    err_before = np.linalg.norm(quat_Log(quat_mul(quat_conj(q), q_true)))
    err_after = np.linalg.norm(quat_Log(quat_mul(quat_conj(q2), q_true)))
    assert err_after < 0.1 * err_before
    assert np.trace(P2) < np.trace(P)


@pytest.mark.parametrize("a_g, use", [(1.0, True), (1.05, True), (0.95, True), (1.2, False),
                                      (0.0, False), (50.0, False), (0.8, False)])
def test_gate(a_g, use):
    assert accel_gate(np.array([0.0, 0.0, a_g * G])) == use


def test_setdown_cancels_surface_tilt():
    bias = np.array([0.15, -0.2, 0.1])
    tilt = quat_Exp(np.radians([2.0, -1.5, 0.0]))
    readings = []
    for spin in (0.0, math.pi):
        q = quat_mul(quat_mul(tilt, Q_SETDOWN), quat_from_euler(0, 0, spin))
        readings.append(np.tile(quat_to_R(q).T @ np.array([0, 0, G]) + bias, (10, 1)))
    ba, bg = setdown_calibration(readings[0], readings[1], np.tile([0.01, 0, -0.02], (20, 1)))
    assert np.allclose(ba[:2], bias[:2], atol=1e-3)        # horizontal: tilt cancelled exactly
    assert abs(ba[2] - bias[2]) < 0.01                     # vertical: only a cos(tilt) residual
    assert np.allclose(bg, [0.01, 0, -0.02])
    assert np.allclose(A_EXPECTED_SETDOWN, [0, 0, -G])


def test_runner_initialises_from_still_accel_then_tracks():
    p = EkfParams(init_samples=50)
    r = EkfRunner(p)
    q_true = quat_from_euler(0.1, -0.05, 0.0)
    a = accel_h(q_true)
    for k in range(60):
        r.step(k * 1e-3, np.zeros(3), a)
    assert r.initialized
    assert np.degrees(np.linalg.norm(quat_Log(quat_mul(quat_conj(r.q), q_true)))) < 0.01
    assert np.allclose(r.linear_accel(), 0, atol=1e-6)


def test_runner_reinitialises_when_time_jumps_back():
    r = EkfRunner(EkfParams(init_samples=20))
    a = accel_h(np.array([1.0, 0, 0, 0]))
    for k in range(100):
        r.step(10.0 + k * 1e-3, np.zeros(3), a)
    assert r.initialized
    for k in range(30):                     # sim restarted at t = 0
        r.step(k * 1e-3, np.zeros(3), a)
    assert r.n_resets == 1 and r.initialized and r.t_last < 1.0
