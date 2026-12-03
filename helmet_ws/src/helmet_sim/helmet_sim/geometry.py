"""Rotation helpers. Quaternions are [w, x, y, z], rotating head (body) -> world.

Frames: world = ENU (x east, y north, z up); head = FLU (x forward, y left, z up), origin at
head CG. Scalar helpers use plain floats so the integration loop stays fast.
"""
from __future__ import annotations

import math

import numpy as np


def quat_from_euler(roll: float, pitch: float, yaw: float):
    """ZYX (yaw-pitch-roll) Euler angles in radians -> [w, x, y, z]."""
    cr, sr = math.cos(roll / 2), math.sin(roll / 2)
    cp, sp = math.cos(pitch / 2), math.sin(pitch / 2)
    cy, sy = math.cos(yaw / 2), math.sin(yaw / 2)
    return [cr * cp * cy + sr * sp * sy,
            sr * cp * cy - cr * sp * sy,
            cr * sp * cy + sr * cp * sy,
            cr * cp * sy - sr * sp * cy]


def quat_mul(a, b):
    aw, ax, ay, az = a
    bw, bx, by, bz = b
    return [aw * bw - ax * bx - ay * by - az * bz,
            aw * bx + ax * bw + ay * bz - az * by,
            aw * by - ax * bz + ay * bw + az * bx,
            aw * bz + ax * by - ay * bx + az * bw]


def quat_exp(wx: float, wy: float, wz: float, dt: float):
    """Quaternion for a rotation of angular velocity w over dt (exact for constant w)."""
    th = math.sqrt(wx * wx + wy * wy + wz * wz) * dt
    if th < 1e-12:
        return [1.0, 0.5 * wx * dt, 0.5 * wy * dt, 0.5 * wz * dt]
    s = math.sin(th / 2) / (th / dt)
    return [math.cos(th / 2), wx * s, wy * s, wz * s]


def quat_rotate(q, v):
    """Rotate vector v (body) into world by q."""
    w, x, y, z = q
    vx, vy, vz = v
    # t = 2 * cross(q.xyz, v)
    tx = 2 * (y * vz - z * vy)
    ty = 2 * (z * vx - x * vz)
    tz = 2 * (x * vy - y * vx)
    return [vx + w * tx + (y * tz - z * ty),
            vy + w * ty + (z * tx - x * tz),
            vz + w * tz + (x * ty - y * tx)]


def quat_rotate_inv(q, v):
    """Rotate vector v (world) into body by q^-1."""
    return quat_rotate([q[0], -q[1], -q[2], -q[3]], v)


def quat_normalize(q):
    n = math.sqrt(sum(c * c for c in q)) or 1.0
    return [c / n for c in q]


def rotmats(q: np.ndarray) -> np.ndarray:
    """(n, 4) [w, x, y, z] -> (n, 3, 3) body->world rotation matrices."""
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


def world_to_body(q: np.ndarray, v_world: np.ndarray) -> np.ndarray:
    """Vectorised R^T v for (n, 4) quats and (n, 3) or (3,) vectors."""
    R = rotmats(q)
    v = np.broadcast_to(v_world, (q.shape[0], 3))
    return np.einsum("nji,nj->ni", R, v)


def body_to_world(q: np.ndarray, v_body: np.ndarray) -> np.ndarray:
    R = rotmats(q)
    v = np.broadcast_to(v_body, (q.shape[0], 3))
    return np.einsum("nij,nj->ni", R, v)


def unit_from_az_el(az_deg: float, el_deg: float) -> np.ndarray:
    az, el = math.radians(az_deg), math.radians(el_deg)
    return np.array([math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)])


def az_el_from_unit(u) -> tuple:
    u = np.asarray(u, dtype=float)
    n = np.linalg.norm(u) or 1.0
    u = u / n
    return math.degrees(math.atan2(u[1], u[0])), math.degrees(math.asin(np.clip(u[2], -1, 1)))


def any_perpendicular(u: np.ndarray, rng: np.random.Generator | None = None) -> np.ndarray:
    """Unit vector perpendicular to u (random azimuth about u if rng is given)."""
    u = np.asarray(u, dtype=float) / (np.linalg.norm(u) or 1.0)
    ref = np.array([0.0, 0.0, 1.0]) if abs(u[2]) < 0.9 else np.array([1.0, 0.0, 0.0])
    e1 = np.cross(u, ref)
    e1 /= np.linalg.norm(e1)
    e2 = np.cross(u, e1)
    phi = rng.uniform(0, 2 * math.pi) if rng is not None else 0.0
    return math.cos(phi) * e1 + math.sin(phi) * e2
