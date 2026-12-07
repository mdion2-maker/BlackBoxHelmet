"""Quaternion and rotation helpers.

Convention: q = [w, x, y, z], rotating head (body) -> world (ENU). ROS messages order quaternions
(x, y, z, w); use to_ros_xyzw / from_ros_xyzw at the ROS boundary only.
"""
from __future__ import annotations

import math

import numpy as np


def quat_mul(a, b):
    aw, ax, ay, az = a
    bw, bx, by, bz = b
    return np.array([aw * bw - ax * bx - ay * by - az * bz,
                     aw * bx + ax * bw + ay * bz - az * by,
                     aw * by - ax * bz + ay * bw + az * bx,
                     aw * bz + ax * by - ay * bx + az * bw])


def quat_conj(q):
    return np.array([q[0], -q[1], -q[2], -q[3]])


def quat_Exp(phi):
    """Rotation vector phi (rad) -> unit quaternion. Exp(phi) = [cos(|phi|/2), sin(|phi|/2) phi/|phi|]."""
    th = np.linalg.norm(phi)
    if th < 1e-12:
        q = np.array([1.0, 0.5 * phi[0], 0.5 * phi[1], 0.5 * phi[2]])
        return q / np.linalg.norm(q)
    return np.concatenate([[np.cos(th / 2)], np.sin(th / 2) * phi / th])


def quat_Log(q):
    """Unit quaternion -> rotation vector (rad), shortest path."""
    q = q if q[0] >= 0 else -q
    v = q[1:]
    s = np.linalg.norm(v)
    if s < 1e-12:
        return 2.0 * v
    return 2.0 * np.arctan2(s, q[0]) * v / s


def quat_to_R(q):
    """Rotation matrix R (body -> world) from q."""
    w, x, y, z = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)],
                     [2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)],
                     [2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)]])


def skew(v):
    """[v]_x such that skew(a) @ b == np.cross(a, b)."""
    return np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])


def quat_from_euler(roll, pitch, yaw):
    """ZYX Euler (rad) -> [w, x, y, z]; same as helmet_sim.geometry.quat_from_euler."""
    cr, sr = math.cos(roll / 2), math.sin(roll / 2)
    cp, sp = math.cos(pitch / 2), math.sin(pitch / 2)
    cy, sy = math.cos(yaw / 2), math.sin(yaw / 2)
    return np.array([cr * cp * cy + sr * sp * sy, sr * cp * cy - cr * sp * sy,
                     cr * sp * cy + sr * cp * sy, cr * cp * sy - sr * sp * cy])


def yaw_of(q):
    w, x, y, z = q
    return math.atan2(2 * (w * z + x * y), 1 - 2 * (y * y + z * z))


def to_ros_xyzw(q):
    """[w, x, y, z] -> (x, y, z, w) for geometry_msgs/Quaternion."""
    return float(q[1]), float(q[2]), float(q[3]), float(q[0])


def from_ros_xyzw(x, y, z, w):
    return np.array([w, x, y, z], dtype=float)
