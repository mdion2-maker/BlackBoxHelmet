"""Sensor models: low-g IMU, high-g accelerometer, gyro, magnetometer, FSR array. Pure numpy.

Every sensor reads only the ground truth (internal rate = sample rate * oversample) and produces
samples at the output rate. Each output sample is the mean of the `oversample` internal samples
that end at its timestamp (an integrating ADC / anti-alias filter), so short pulses are sampled
realistically and carry the small group delay a real sensor has.

Units: accel m/s^2 (specific force, gravity included, as sensor_msgs/Imu), gyro rad/s, mag tesla,
FSR newtons. Noise values are standard deviations per output sample.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np

from .geometry import unit_from_az_el, world_to_body

G = 9.80665
# Earth field in Boston, ENU (east, north, up), tesla. |B| ~ 51.5 uT, inclination ~66 deg,
# declination ~ -14 deg (NOAA WMM; verify for the date you need).
EARTH_FIELD_ENU_T = (-5.1e-6, 20.3e-6, -47.0e-6)


def _merge(dc_cls, d):
    obj = dc_cls()
    for k, v in (d or {}).items():
        if hasattr(obj, k):
            setattr(obj, k, type(getattr(obj, k))(v) if not isinstance(getattr(obj, k), (list, tuple)) else list(v))
    return obj


@dataclass
class AccelConfig:
    range_g: float = 16.0
    noise_g: float = 0.003          # ~70 ug/sqrt(Hz) at 1 kHz plus margin
    bias_g: float = 0.02            # std of the constant per-axis bias
    scale_error: float = 0.005      # std of the per-axis scale factor error
    resolution_g: float = 16.0 / 32768
    enabled: bool = True


@dataclass
class HighGConfig(AccelConfig):
    range_g: float = 200.0
    noise_g: float = 0.12           # ADXL375-class: 5 mg/sqrt(Hz)
    bias_g: float = 0.3
    scale_error: float = 0.01
    resolution_g: float = 0.049


@dataclass
class GyroConfig:
    range_dps: float = 4000.0
    noise_rad_s: float = 0.002
    bias_rad_s: float = 0.01        # std of the initial bias
    bias_rw: float = 5e-4           # random-walk density, rad/s/sqrt(s)
    scale_error: float = 0.005
    resolution_dps: float = 4000.0 / 32768
    enabled: bool = True


@dataclass
class MagConfig:
    rate_hz: float = 100.0
    noise_t: float = 0.3e-6
    hard_iron_t: float = 8e-6       # std per axis of the constant offset
    soft_iron: float = 0.02         # std of off-identity soft-iron matrix entries
    resolution_t: float = 0.15e-6
    field_enu_t: list = field(default_factory=lambda: list(EARTH_FIELD_ENU_T))
    enabled: bool = True


@dataclass
class FsrConfig:
    # "fibonacci": Maggie's layout (helmet_impact/config/sensor_layout.yaml) -- same algorithm,
    #   sensor IDs, order and per-sensor areas, so /helmet/pressure feeds her node directly.
    #   Keep lattice_n / min_elevation_deg / shell_semi_axes_m in sync with her yaml.
    # "rings": rings of sensors, [elevation_deg, count, azimuth_offset_deg] each.
    layout: str = "fibonacci"
    lattice_n: int = 15
    min_elevation_deg: float = -45.0   # below ear level (back of the neck); = Maggie's yaml
    shell_semi_axes_m: list = field(default_factory=lambda: [0.12, 0.12, 0.12])
    rings: list = field(default_factory=lambda: [[10.0, 8, 0.0], [40.0, 5, 36.0], [70.0, 2, 90.0], [90.0, 1, 0.0]])
    shell_radius_m: float = 0.12
    spread_sigma_deg: float = 25.0
    max_force_n: float = 50000.0     # per sensor; effectively unclipped (set lower to study saturation)
    noise_rel: float = 0.03
    noise_n: float = 0.05
    baseline_n: list = field(default_factory=lambda: [0.2, 1.5])  # per-sensor U(lo, hi) when worn
    baseline_fluct: float = 0.2     # relative slow fluctuation of the worn baseline
    dead_sensors: list = field(default_factory=list)
    enabled: bool = True


@dataclass
class SensorConfig:
    accel: AccelConfig = field(default_factory=AccelConfig)
    high_g: HighGConfig = field(default_factory=HighGConfig)
    gyro: GyroConfig = field(default_factory=GyroConfig)
    mag: MagConfig = field(default_factory=MagConfig)
    fsr: FsrConfig = field(default_factory=FsrConfig)
    imu_lever_arm_m: list = field(default_factory=lambda: [0.0, 0.0, 0.0])
    noise_scale: float = 1.0        # global multiplier on every noise term (for sweeps)

    @classmethod
    def from_dict(cls, d: dict | None) -> "SensorConfig":
        d = d or {}
        return cls(
            accel=_merge(AccelConfig, d.get("accel")),
            high_g=_merge(HighGConfig, d.get("high_g")),
            gyro=_merge(GyroConfig, d.get("gyro")),
            mag=_merge(MagConfig, d.get("mag")),
            fsr=_merge(FsrConfig, d.get("fsr")),
            imu_lever_arm_m=list(d.get("imu_lever_arm_m", [0.0, 0.0, 0.0])),
            noise_scale=float(d.get("noise_scale", 1.0)),
        )


def fibonacci_layout(n_lattice: int, semi_axes, min_elevation_deg: float):
    """Same as helmet_impact.impact_math.fibonacci_layout (Gonzalez 2010 lattice stretched onto
    an ellipsoid shell, points below the rim cut, numbered top down). Returns shell points (m)
    and the shell area each sensor stands for (m^2, Nanson's formula)."""
    if n_lattice % 2 == 0:
        raise ValueError("Fibonacci lattice needs an odd number of points (2n + 1)")
    a, b, c = (float(v) for v in semi_axes)
    n = (n_lattice - 1) // 2
    phi = (1 + math.sqrt(5)) / 2
    pts, areas = [], []
    for i in range(n, -n - 1, -1):
        lat = math.asin(2 * i / n_lattice)
        lon = 2 * math.pi * i / phi
        ux, uy, uz = math.cos(lat) * math.cos(lon), math.cos(lat) * math.sin(lon), math.sin(lat)
        x, y, z = a * ux, b * uy, c * uz
        if math.degrees(math.atan2(z, math.hypot(x, y))) < min_elevation_deg:
            continue
        stretch = a * b * c * math.sqrt((ux / a) ** 2 + (uy / b) ** 2 + (uz / c) ** 2)
        pts.append([x, y, z])
        areas.append(4 * math.pi / n_lattice * stretch)
    return np.array(pts), np.array(areas)


def fsr_layout(cfg: FsrConfig) -> dict:
    if cfg.layout == "fibonacci":
        pts, areas = fibonacci_layout(cfg.lattice_n, cfg.shell_semi_axes_m, cfg.min_elevation_deg)
        pos = pts / np.linalg.norm(pts, axis=1, keepdims=True)
        az = np.degrees(np.arctan2(pos[:, 1], pos[:, 0]))
        el = np.degrees(np.arcsin(np.clip(pos[:, 2], -1, 1)))
        names = [f"fsr_{i:02d}_az{a:+04.0f}_el{e:+03.0f}" for i, (a, e) in enumerate(zip(az, el))]
        return dict(names=names, azimuth_deg=az, elevation_deg=el, position=pos, shell_points_m=pts,
                    area_m2=areas, shell_radius_m=float(np.mean(cfg.shell_semi_axes_m)),
                    spread_sigma_deg=cfg.spread_sigma_deg)
    az, el = [], []
    for ring in cfg.rings:
        e, cnt, off = float(ring[0]), int(ring[1]), float(ring[2]) if len(ring) > 2 else 0.0
        for i in range(cnt):
            a = (off + 360.0 * i / cnt + 180.0) % 360.0 - 180.0
            az.append(a)
            el.append(e if cnt > 1 or e < 89.9 else 90.0)
    pos = np.array([unit_from_az_el(a, e) for a, e in zip(az, el)])
    names = [f"fsr_{i:02d}_az{a:+04.0f}_el{e:02.0f}" for i, (a, e) in enumerate(zip(az, el))]
    r = cfg.shell_radius_m
    # equal share of the covered cap (from the lowest ring's elevation up to the crown)
    cap = 2 * math.pi * r * r * (1 - math.sin(math.radians(min(el) - 15.0)))
    return dict(names=names, azimuth_deg=np.array(az), elevation_deg=np.array(el), position=pos,
                shell_points_m=pos * r, area_m2=np.full(len(az), cap / len(az)),
                shell_radius_m=r, spread_sigma_deg=cfg.spread_sigma_deg)


def fsr_weights(layout: dict, location, sigma_deg: float) -> np.ndarray:
    """Fraction of a contact force seen by each sensor (Gaussian in angular distance, sums to 1)."""
    u = np.asarray(location, dtype=float)
    u = u / (np.linalg.norm(u) or 1.0)
    ang = np.degrees(np.arccos(np.clip(layout["position"] @ u, -1.0, 1.0)))
    w = np.exp(-0.5 * (ang / sigma_deg) ** 2)
    s = w.sum()
    return w / s if s > 1e-9 else w


def _decimate(x: np.ndarray, os_: int) -> np.ndarray:
    m = x.shape[0] // os_
    return x[: m * os_].reshape(m, os_, *x.shape[1:]).mean(axis=1)


def _quantize(x, res):
    return np.round(x / res) * res if res > 0 else x


class SensorSuite:
    def __init__(self, cfg: SensorConfig, rng: np.random.Generator):
        self.cfg = cfg
        self.rng = rng
        self.layout = fsr_layout(cfg.fsr)

    def measure(self, truth, os_: int, glitches: list | None = None) -> dict:
        cfg, rng = self.cfg, self.rng
        ns = cfg.noise_scale
        idx = np.arange(os_ - 1, truth.t.size, os_)
        t = truth.t[idx]
        m = t.size
        fs_out = truth.fs / os_

        # specific force at the IMU, head frame (internal rate)
        f_b = world_to_body(truth.q, truth.a_w + np.array([0.0, 0.0, G]))
        r = np.asarray(cfg.imu_lever_arm_m, dtype=float)
        if np.any(r):
            f_b = f_b + np.cross(truth.alpha_b, r) + np.cross(truth.w_b, np.cross(truth.w_b, r))
        f_out = _decimate(f_b, os_)
        w_out = _decimate(truth.w_b, os_)
        out = dict(t=t, fs=fs_out, layout=self.layout)
        meta = {}

        def accel(c: AccelConfig, key):
            bias = rng.normal(0, c.bias_g, 3) * G
            scale = 1.0 + rng.normal(0, c.scale_error, 3)
            y = f_out * scale + bias + rng.normal(0, c.noise_g * G * ns, (m, 3))
            for gl in glitches or []:
                if key in gl.get("channels", ["accel"]):
                    k0 = int(round(float(gl["t_s"]) * fs_out))
                    nsamp = int(gl.get("samples", 1))
                    ax = int(gl.get("axis", 0))
                    if 0 <= k0 < m:
                        y[k0:k0 + nsamp, ax] += float(gl.get("peak_g", 40.0)) * G * float(gl.get("sign", 1.0))
            y = _quantize(y, c.resolution_g * G)
            y = np.clip(y, -c.range_g * G, c.range_g * G)
            meta[key] = dict(bias_mps2=bias.tolist(), scale=scale.tolist())
            return y

        if cfg.accel.enabled:
            out["accel"] = accel(cfg.accel, "accel")
        if cfg.high_g.enabled:
            out["high_g"] = accel(cfg.high_g, "high_g")

        if cfg.gyro.enabled:
            c = cfg.gyro
            b0 = rng.normal(0, c.bias_rad_s, 3)
            rw = np.cumsum(rng.normal(0, c.bias_rw * math.sqrt(1.0 / fs_out), (m, 3)), axis=0)
            bias = b0 + rw
            scale = 1.0 + rng.normal(0, c.scale_error, 3)
            y = w_out * scale + bias + rng.normal(0, c.noise_rad_s * ns, (m, 3))
            y = _quantize(y, math.radians(c.resolution_dps))
            lim = math.radians(c.range_dps)
            out["gyro"] = np.clip(y, -lim, lim)
            out["gyro_bias_true"] = bias
            meta["gyro"] = dict(initial_bias_rad_s=b0.tolist(), scale=scale.tolist())

        if cfg.mag.enabled:
            c = cfg.mag
            stride = max(1, int(round(fs_out / c.rate_hz)))
            midx = np.arange(stride - 1, m, stride)
            q_m = truth.q[idx[midx]]
            b_b = world_to_body(q_m, np.asarray(c.field_enu_t, dtype=float))
            hard = rng.normal(0, c.hard_iron_t, 3)
            soft = np.eye(3) + rng.normal(0, c.soft_iron, (3, 3))
            soft = 0.5 * (soft + soft.T)
            y = b_b @ soft.T + hard + rng.normal(0, c.noise_t * ns, (midx.size, 3))
            out["mag_t"] = t[midx]
            out["mag"] = _quantize(y, c.resolution_t)
            meta["mag"] = dict(hard_iron_t=hard.tolist(), soft_iron=soft.tolist())

        if cfg.fsr.enabled:
            out["fsr"] = self._fsr(truth, os_, idx, m, ns)
        out["sensor_meta"] = meta
        return out

    def _fsr(self, truth, os_, idx, m, ns):
        c = self.cfg.fsr
        lay = self.layout
        nf = len(lay["names"])
        tt = truth.t
        force = np.zeros((tt.size, nf))
        for ct in truth.contacts:
            k0 = np.searchsorted(tt, ct.t0)
            k1 = np.searchsorted(tt, ct.t1, side="right")
            if k1 <= k0:
                continue
            seg = tt[k0:k1]
            mag = ct.force_n * (np.sin(np.pi * (seg - ct.t0) / (ct.t1 - ct.t0)) if ct.pulse else np.ones_like(seg))
            force[k0:k1] += np.outer(np.clip(mag, 0, None), fsr_weights(lay, ct.location, c.spread_sigma_deg))
        f = _decimate(force, os_)
        worn = truth.worn[idx]
        lo, hi = c.baseline_n
        base = self.rng.uniform(lo, hi, nf) * np.where(lay["elevation_deg"] >= 30, 1.0, 0.6)
        fs_out = truth.fs / os_
        fl = 1.0 + c.baseline_fluct * np.clip(
            np.cumsum(self.rng.normal(0, 1, (m, 1)), axis=0) / math.sqrt(fs_out * 2.0), -2, 2)
        f = f + worn[:, None] * base[None, :] * fl
        f = f * (1.0 + self.rng.normal(0, c.noise_rel * ns, f.shape)) + self.rng.normal(0, c.noise_n * ns, f.shape)
        if c.dead_sensors:
            f[:, [int(i) for i in c.dead_sensors]] = 0.0
        return np.clip(f, 0.0, c.max_force_n)
