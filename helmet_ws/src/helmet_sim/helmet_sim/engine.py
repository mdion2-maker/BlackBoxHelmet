"""Ground-truth motion engine. Pure Python/numpy, no ROS.

Generates head (or helmet, when unworn) kinematics at the internal rate
(sample_rate_hz * oversample) from a resolved scenario: a sequence of motion phases plus impact
pulses. Truth comes first; sensor models only ever read the truth arrays.

Phase types
  idle, walk, ride, carry, shake   "held" phases: a soft 1 Hz tracking loop keeps the head on its
                                   nominal path (models neck/body), saturated at hold_max_g
  brake, launch                    prescribed world-frame acceleration (crash sequence)
  freefall                         specific force = 0 (a = g), constant tumble rate; by default
                                   ends on ground contact, which fires the phase's `end_impact`
  tumble, slide                    on the ground: sliding friction, v_z = 0; slide ends when stopped
  rest                             motionless on the ground (static contact force on the FSRs)

Impact pulses: half-sine a(t) = A sin(pi t / T) with a matching half-sine angular-velocity pulse
about the torque axis (contact point x force direction), duration factor * T long.
  frame: body   A along an inward direction at a head-frame contact point (`location`)
  frame: world  e.g. the ground; with delta_v: auto, A is derived from the velocity at contact
                (restitution, friction), so drop/crash severities follow from the physics.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np
from scipy.signal import butter, sosfilt

from .geometry import (any_perpendicular, az_el_from_unit, quat_exp, quat_from_euler, quat_mul,
                       quat_normalize, quat_rotate, quat_rotate_inv, unit_from_az_el, world_to_body)

G = 9.80665
HELD = {"idle", "walk", "ride", "carry", "shake"}
GROUND = {"tumble", "slide", "rest"}


@dataclass
class Contact:
    """Force on the shell for the FSR model. Half-sine if pulse, else constant in [t0, t1]."""
    t0: float
    t1: float
    force_n: float
    location: np.ndarray   # head-frame unit vector
    pulse: bool


@dataclass
class Truth:
    fs: float
    t: np.ndarray
    q: np.ndarray          # (n, 4) w, x, y, z  head -> world
    p: np.ndarray          # world position, m
    v: np.ndarray          # world velocity, m/s
    a_w: np.ndarray        # world kinematic acceleration (gravity not included), m/s^2
    a_b: np.ndarray        # same, head frame
    w_b: np.ndarray        # angular velocity, head frame, rad/s
    alpha_b: np.ndarray    # angular acceleration, head frame, rad/s^2
    worn: np.ndarray       # bool
    phase: np.ndarray      # int index into phase_names
    impact_id: np.ndarray  # int, -1 if none active
    phase_names: list
    contacts: list = field(default_factory=list)
    impacts: list = field(default_factory=list)  # dicts describing each scheduled pulse


def _band_noise(rng, m, fs, lo, hi, rms, dims=3):
    x = rng.standard_normal((m + 2000, dims))
    hi = min(hi, 0.45 * fs)
    if lo <= 0:
        sos = butter(2, hi, btype="low", fs=fs, output="sos")
    else:
        sos = butter(2, [lo, hi], btype="band", fs=fs, output="sos")
    y = sosfilt(sos, x, axis=0)[2000:]
    sd = y.std(axis=0)
    sd[sd == 0] = 1.0
    return y * (np.asarray(rms, dtype=float) / sd)


class Engine:
    def __init__(self, scn: dict):
        self.scn = scn
        self.fs_out = float(scn.get("sample_rate_hz", 1000.0))
        self.os = int(scn.get("oversample", 4))
        self.fs = self.fs_out * self.os
        self.dt = 1.0 / self.fs
        self.rng = np.random.default_rng(int(scn.get("seed", 0)) + 7919)
        # 4.32 kg: mean adult male head, Yoganandan et al. 2009 (same as Maggie's helmet_impact)
        self.head_mass = float(scn.get("head_mass_kg", 4.32))
        self.helmet_mass = float(scn.get("helmet_mass_kg", 1.4))
        self.ground_z = float(scn.get("ground_z_m", 0.15))
        self.ground_wn = 2 * math.pi * float(scn.get("ground_settle_hz", 2.0))   # soft ground contact
        self.hold_max = float(scn.get("hold_max_g", 3.0)) * G
        self.hold_wn = 2 * math.pi * float(scn.get("hold_hz", 1.0))
        self.default_worn = bool(scn.get("worn", True))
        # lowest elevation for `location: random` hits = the shell rim (Maggie's -45 deg layout,
        # back of the neck included)
        self.rim_deg = float(scn.get("hit_min_elevation_deg", -45.0))

    # ------------------------------------------------------------------ base motion
    def _base(self, ptype, prm, m, heading):
        """World-frame acceleration and head-frame angular velocity of a phase, (m, 3) each."""
        fs, rng = self.fs, self.rng
        t = np.arange(m) / fs
        a = np.zeros((m, 3))
        w = np.zeros((m, 3))
        hx, hy = heading
        fwd = np.array([hx, hy, 0.0])
        left = np.array([-hy, hx, 0.0])
        up = np.array([0.0, 0.0, 1.0])
        if ptype in ("idle", "rest_like"):
            a += _band_noise(rng, m, fs, 0, 2.0, prm.get("sway_accel_mps2", 0.05))
            w += _band_noise(rng, m, fs, 0, 1.0, prm.get("sway_rad_s", 0.08))
        elif ptype in ("walk", "carry"):
            f = float(prm.get("step_hz", 1.9))
            bob = float(prm.get("bob_mps2", 2.5))
            ph = rng.uniform(0, 2 * math.pi, 4)
            a += np.outer(bob * np.sin(2 * math.pi * f * t + ph[0]) +
                          0.3 * bob * np.sin(4 * math.pi * f * t + ph[1]), up)
            a += np.outer(0.4 * bob * np.sin(2 * math.pi * f * t + ph[2]), fwd)
            a += np.outer(0.25 * bob * np.sin(math.pi * f * t + ph[3]), left)
            if ptype == "walk":
                w[:, 1] = 0.25 * np.sin(2 * math.pi * f * t + ph[0])
                w[:, 2] = 0.15 * np.sin(math.pi * f * t + ph[3])
                w[:, 0] = 0.10 * np.sin(math.pi * f * t + ph[2])
                w += _band_noise(rng, m, fs, 0, 1.0, prm.get("look_rad_s", 0.1))
            else:  # helmet swinging from a hand
                sw = float(prm.get("swing_rad_s", 1.5))
                w[:, 1] = sw * np.sin(math.pi * f * t + ph[1])
                w[:, 0] = 0.3 * sw * np.sin(math.pi * f * t + ph[2])
        elif ptype in ("ride", "brake", "slide"):
            vib = float(prm.get("vib_rms_mps2", 0.6 if ptype == "ride" else 0.3))
            lo, hi = prm.get("vib_band_hz", [5.0, 30.0])
            a += _band_noise(rng, m, fs, lo, hi, [0.3 * vib, 0.3 * vib, vib])
            eng_hz = float(prm.get("engine_hz", 60.0))
            eng = float(prm.get("engine_mps2", 0.2 if ptype != "slide" else 0.0))
            if eng > 0:
                a += eng * np.sin(2 * math.pi * eng_hz * t)[:, None] * np.array([0.5, 0.3, 1.0])
            w += _band_noise(rng, m, fs, 3.0, 20.0, prm.get("vib_rad_s", 0.05))
            if ptype == "ride":
                w[:, 2] += _band_noise(rng, m, fs, 0, 0.6, prm.get("head_turn_rad_s", 0.4), 1)[:, 0]
        elif ptype == "shake":
            f = float(prm.get("freq_hz", 3.0))
            amp = float(prm.get("amp_rad_s", 8.0))
            axis = np.asarray(prm.get("axis", [0, 0, 1]), dtype=float)
            axis /= np.linalg.norm(axis)
            env = np.clip(t / 0.15, 0, 1)
            w += np.outer(env * amp * np.sin(2 * math.pi * f * t), axis)
        return a, w

    # ------------------------------------------------------------------ impacts
    def _make_pulse(self, spec, t, q, v, worn, landing=False):
        rng = self.rng
        T = float(spec.get("duration_ms", 10.0)) * 1e-3
        frame = spec.get("frame", "world" if landing else "body")
        kind = spec.get("kind", ("head_impact" if worn else "drop_impact"))
        contact = bool(spec.get("contact", True))
        rot = spec.get("rotation", {}) or {}
        tr_factor = float(rot.get("duration_factor", 2.0))
        per_g = float(rot.get("per_g", 0.25))
        e = float(spec.get("restitution", 0.2))
        mu = float(spec.get("friction", 0.0))

        if frame == "body":
            loc = spec.get("location", "random")
            if loc == "random" or loc is None:
                az = rng.uniform(-180, 180)
                el = math.degrees(math.asin(rng.uniform(math.sin(math.radians(self.rim_deg)), math.sin(math.radians(85)))))
            else:
                az, el = float(loc.get("azimuth_deg", 0.0)), float(loc.get("elevation_deg", 0.0))
            p_b = unit_from_az_el(az, el)
            ob = math.radians(float(spec.get("obliquity_deg", 0.0)))
            tang = any_perpendicular(p_b, rng)
            d_b = -math.cos(ob) * p_b + math.sin(ob) * tang
            A = float(spec.get("peak_g", 50.0)) * G
            A_vec_b = A * d_b
            A_vec_w = np.asarray(quat_rotate(q, A_vec_b))
            dv = 2 * A * T / math.pi
        else:
            n_w = np.asarray(spec.get("normal", [0.0, 0.0, 1.0]), dtype=float)
            n_w /= np.linalg.norm(n_w)
            if spec.get("delta_v", "auto") == "auto" and "peak_g" not in spec:
                vv = np.asarray(v, dtype=float)
                vn = float(vv @ n_w)
                dvn = (1.0 + e) * max(-vn, 0.0)
                vt = vv - vn * n_w
                vt_mag = float(np.linalg.norm(vt))
                dvt = min(mu * dvn, vt_mag)
                dv_vec = dvn * n_w - (dvt * vt / vt_mag if vt_mag > 1e-6 else 0.0)
            else:
                dirw = np.asarray(spec.get("direction_world", n_w), dtype=float)
                dirw /= np.linalg.norm(dirw)
                dv_vec = float(spec.get("peak_g", 5.0)) * G * 2 * T / math.pi * dirw
            dv = float(np.linalg.norm(dv_vec))
            A_vec_w = (math.pi / (2 * T)) * dv_vec
            A = float(np.linalg.norm(A_vec_w))
            d_b = np.asarray(quat_rotate_inv(q, A_vec_w / A)) if A > 0 else np.array([0, 0, 1.0])
            p_b = np.asarray(quat_rotate_inv(q, -n_w)) if contact else -d_b
            A_vec_b = None

        peak_g = A / G
        cross = np.cross(p_b, d_b)
        sin_ob = float(np.linalg.norm(cross))
        axis = cross / sin_ob if sin_ob > 0.05 else any_perpendicular(d_b, rng)
        omega = rot.get("peak_rad_s", "auto")
        if omega == "auto" or omega is None:
            # field data: helmeted ~100 g hits reach ~15-40 rad/s; glancing hits rotate more
            omega = per_g * peak_g * (0.5 + 0.5 * sin_ob)
        omega = float(omega)
        mass = (self.head_mass + self.helmet_mass) if worn else self.helmet_mass
        # contact force split at the shell: normal (pushing into the shell along -location)
        # and tangential (friction / sliding), for checking the estimators' force split
        f_vec = (mass * A if contact else 0.0) * np.asarray(d_b, dtype=float)
        p_u = np.asarray(p_b, dtype=float) / (np.linalg.norm(p_b) or 1.0)
        f_norm = max(0.0, float(-f_vec @ p_u))
        f_tan = float(np.linalg.norm(f_vec - (f_vec @ p_u) * p_u))
        return dict(
            force_normal_n=f_norm, force_tangential_n=f_tan,
            t0=t, T=T, Tr=tr_factor * T, frame=frame, kind=kind, contact=contact, worn=worn,
            A_b=None if A_vec_b is None else list(A_vec_b), A_w=list(A_vec_w),
            Om=list(omega * axis), peak_g_cmd=peak_g, delta_v=dv, location=p_b, direction=d_b,
            force_n=mass * A if contact else 0.0, omega_cmd=omega,
        )

    # ------------------------------------------------------------------ main loop
    def run(self) -> Truth:
        scn = self.scn
        dur = float(scn.get("duration_s", 10.0))
        n = int(round(dur * self.fs_out)) * self.os
        dt = self.dt
        init = scn.get("initial", {}) or {}
        yaw = math.radians(float(init.get("yaw_deg", 0.0)))
        q = quat_normalize(quat_from_euler(math.radians(float(init.get("roll_deg", 0.0))),
                                           math.radians(float(init.get("pitch_deg", 0.0))), yaw))
        heading = (math.cos(yaw), math.sin(yaw))
        p = [0.0, 0.0, float(init.get("height_m", 1.7))]
        spd = float(init.get("speed_mps", 0.0))
        v = [spd * heading[0], spd * heading[1], 0.0]

        phases = list(scn.get("phases") or [{"type": "idle"}])
        names = [f"{i}:{ph.get('name', ph['type'])}" for i, ph in enumerate(phases)]
        pending = sorted((dict(x) for x in scn.get("impacts") or []), key=lambda x: x["t_s"])

        Q = np.zeros((n, 4)); P = np.zeros((n, 3)); V = np.zeros((n, 3))
        AW = np.zeros((n, 3)); WB = np.zeros((n, 3))
        WORN = np.zeros(n, dtype=bool); PH = np.zeros(n, dtype=np.int16)
        IMP = np.full(n, -1, dtype=np.int32)
        contacts: list[Contact] = []
        impacts: list[dict] = []
        active: list[dict] = []

        st = dict(pi=-1, k0=0, t0=0.0, base_a=None, base_w=None, pref=None, vref=None,
                  tumble=[0.0, 0.0, 0.0], landing_until=None, rest_contact=None,
                  w_base=[0.0, 0.0, 0.0], w_carry=[0.0, 0.0, 0.0], w_off=[0.0, 0.0, 0.0])
        blend_tau = float(scn.get("phase_blend_s", 0.08))

        def start_phase(idx, k, t):
            nonlocal v
            if st["rest_contact"] is not None:
                st["rest_contact"].t1 = t
                st["rest_contact"] = None
            st["pi"], st["k0"], st["t0"] = idx, k, t
            st["w_carry"] = list(st["w_base"])  # angular velocity blends smoothly into the new phase
            ph = phases[idx]
            ptype = ph["type"]
            hv = math.hypot(v[0], v[1])
            hd = (v[0] / hv, v[1] / hv) if hv > 0.5 else heading
            add = ph.get("v_add_mps")
            if add:  # [forward, left, up] relative to heading
                v = [v[0] + add[0] * hd[0] - add[1] * hd[1], v[1] + add[0] * hd[1] + add[1] * hd[0], v[2] + add[2]]
            if "speed_mps" in ph and ph.get("set_speed", idx == 0):
                s = float(ph["speed_mps"])
                v = [s * hd[0], s * hd[1], v[2]]
            m = n - k
            st["base_a"], st["base_w"] = self._base(ptype if ptype != "tumble" else "slide", ph, m, hd)
            if ptype in HELD:
                s = float(ph.get("speed_mps", 0.0 if ptype in ("idle", "shake", "carry") else hv))
                st["vref"] = [s * hd[0], s * hd[1], 0.0]
                st["pref"] = [p[0], p[1], float(ph.get("height_m", p[2]))]
            if ptype in ("freefall", "tumble"):
                rate = float(ph.get("tumble_rad_s", ph.get("rate_rad_s", 0.0)))
                ax = self.rng.standard_normal(3)
                ax /= np.linalg.norm(ax)
                st["tumble"] = list(rate * ax)
            # angular-velocity offset that decays over blend_tau: no step change at the boundary
            w0 = np.asarray(st["base_w"][0]) if ptype not in ("freefall", "rest") else np.zeros(3)
            if ptype == "tumble":
                w0 = w0 + np.asarray(st["tumble"])
            st["w_off"] = (np.asarray(st["w_carry"]) - w0).tolist()
            if ptype == "rest" and ph.get("ground_contact", True):
                worn_now = bool(ph.get("worn", self.default_worn))
                mass = (self.head_mass + self.helmet_mass) if worn_now else self.helmet_mass
                loc = np.asarray(quat_rotate_inv(q, [0.0, 0.0, -1.0]))
                c = Contact(t, dur + 1.0, mass * G, loc, False)
                contacts.append(c)
                st["rest_contact"] = c
            for imp in ph.get("impacts") or []:
                imp = dict(imp)
                imp["t_s"] = t + float(imp.pop("offset_s", 0.0))
                pending.append(imp)
            pending.sort(key=lambda x: x["t_s"])

        def add_pulse(spec, t, landing=False):
            worn_now = bool(phases[st["pi"]].get("worn", self.default_worn))
            pl = self._make_pulse(spec, t, q, v, worn_now, landing)
            pl["id"] = len(impacts)
            impacts.append(pl)
            active.append(pl)
            if pl["contact"] and pl["force_n"] > 0:
                contacts.append(Contact(t, t + pl["T"], pl["force_n"], pl["location"], True))
            return pl

        start_phase(0, 0, 0.0)
        for k in range(n):
            t = k * dt
            ph = phases[st["pi"]]
            ptype = ph["type"]
            # ---- phase transitions
            if st["landing_until"] is not None and t >= st["landing_until"]:
                st["landing_until"] = None
                if st["pi"] + 1 < len(phases):
                    start_phase(st["pi"] + 1, k, t)
                else:
                    phases.append({"type": "rest", "worn": ph.get("worn", self.default_worn)})
                    names.append(f"{len(phases) - 1}:rest")
                    start_phase(len(phases) - 1, k, t)
            elif "duration_s" in ph and t - st["t0"] >= float(ph["duration_s"]) and st["pi"] + 1 < len(phases):
                start_phase(st["pi"] + 1, k, t)
            ph = phases[st["pi"]]
            ptype = ph["type"]
            while pending and pending[0]["t_s"] <= t + 1e-12:
                add_pulse(pending.pop(0), t)

            worn_now = bool(ph.get("worn", self.default_worn))
            j = k - st["k0"]
            if st["landing_until"] is not None:  # in contact: rotation carries on, the pulse changes it
                ax_, ay_, az_ = 0.0, 0.0, 0.0
                wx, wy, wz = st["w_base"]
            elif ptype == "freefall":
                ax_, ay_, az_ = 0.0, 0.0, -G
                wx, wy, wz = st["tumble"]
                bl = math.exp(-(t - st["t0"]) / blend_tau)
                wc = st["w_carry"]
                wx += (wc[0] - wx) * bl
                wy += (wc[1] - wy) * bl
                wz += (wc[2] - wz) * bl
            elif ptype == "rest":  # settles within ~blend_tau
                ax_ = ay_ = az_ = 0.0
                bl = math.exp(-(t - st["t0"]) / blend_tau)
                wc = st["w_carry"]
                wx, wy, wz = wc[0] * bl, wc[1] * bl, wc[2] * bl
            else:
                ba, bw = st["base_a"][j], st["base_w"][j]
                ax_, ay_, az_ = float(ba[0]), float(ba[1]), float(ba[2])
                wx, wy, wz = float(bw[0]), float(bw[1]), float(bw[2])
                if ptype in ("brake", "slide", "tumble"):
                    decel = float(ph.get("decel_g", ph.get("mu", 0.6))) * G
                    hv = math.hypot(v[0], v[1])
                    if hv > 1e-3:
                        dec = min(decel, hv / dt)
                        ax_ -= dec * v[0] / hv
                        ay_ -= dec * v[1] / hv
                    if ptype == "tumble":
                        decay = math.exp(-(t - st["t0"]) / float(ph.get("decay_s", 1.0)))
                        wx += st["tumble"][0] * decay
                        wy += st["tumble"][1] * decay
                        wz += st["tumble"][2] * decay

                elif ptype == "launch":  # half-sine shaped pitch-over impulse (non-contact)
                    hv = math.hypot(v[0], v[1])
                    hd = (v[0] / hv, v[1] / hv) if hv > 0.5 else heading
                    shape = math.sin(math.pi * min((t - st["t0"]) / float(ph.get("duration_s", 0.15)), 1.0))
                    fg = float(ph.get("accel_fwd_g", -2.0)) * G * shape
                    ax_ += fg * hd[0]
                    ay_ += fg * hd[1]
                    az_ += float(ph.get("accel_up_g", 2.0)) * G * shape
                    ramp = min((t - st["t0"]) / float(ph.get("duration_s", 0.15)), 1.0)
                    wy += float(ph.get("pitch_rate_rad_s", 4.0)) * ramp
                elif ptype in HELD:
                    pr, vr = st["pref"], st["vref"]
                    kp, kd = self.hold_wn ** 2, 2.0 * self.hold_wn
                    cx = -kp * (p[0] - pr[0]) - kd * (v[0] - vr[0])
                    cy = -kp * (p[1] - pr[1]) - kd * (v[1] - vr[1])
                    cz = -kp * (p[2] - pr[2]) - kd * (v[2] - vr[2])
                    cm = math.sqrt(cx * cx + cy * cy + cz * cz)
                    if cm > self.hold_max:
                        s = self.hold_max / cm
                        cx, cy, cz = cx * s, cy * s, cz * s
                    ax_ += cx
                    ay_ += cy
                    az_ += cz
                    pr[0] += vr[0] * dt
                    pr[1] += vr[1] * dt
                if ptype != "launch":
                    bl = math.exp(-(t - st["t0"]) / blend_tau)
                    wo = st["w_off"]
                    wx += wo[0] * bl
                    wy += wo[1] * bl
                    wz += wo[2] * bl

            st["w_base"] = [wx, wy, wz]
            imp_now = -1
            if active:
                keep = []
                for pl in active:
                    tau = t - pl["t0"]
                    if tau <= pl["T"]:
                        s = math.sin(math.pi * tau / pl["T"])
                        if pl["A_b"] is not None:
                            aw = quat_rotate(q, (pl["A_b"][0] * s, pl["A_b"][1] * s, pl["A_b"][2] * s))
                        else:
                            aw = (pl["A_w"][0] * s, pl["A_w"][1] * s, pl["A_w"][2] * s)
                        ax_ += aw[0]
                        ay_ += aw[1]
                        az_ += aw[2]
                        imp_now = pl["id"]
                    if tau <= pl["Tr"]:
                        s = math.sin(math.pi * tau / pl["Tr"])
                        wx += pl["Om"][0] * s
                        wy += pl["Om"][1] * s
                        wz += pl["Om"][2] * s
                    if tau <= max(pl["T"], pl["Tr"]):
                        keep.append(pl)
                active[:] = keep

            # ---- lying on the ground (rest): soft vertical contact instead of a hard clamp. The
            # landing pulse (restitution) leaves the head with a rebound speed; a critically damped
            # spring-damper (body and ground giving way) takes it out over ~0.3 s. Before, v_z was
            # set to 0 with no acceleration, so the sensors' acceleration and the true velocity
            # disagreed by the rebound speed (~15 % of the impact speed after a fall). Tumble and
            # slide keep the hard clamp: bouncing there would change the EKF's crash results.
            if ptype == "rest" and st["landing_until"] is None:
                dz = p[2] - self.ground_z
                if abs(v[2]) > 1e-4 or abs(dz) > 1e-5:
                    az_ += -2.0 * self.ground_wn * v[2] - self.ground_wn ** 2 * dz

            Q[k] = q
            P[k] = p
            V[k] = v
            AW[k] = (ax_, ay_, az_)
            WB[k] = (wx, wy, wz)
            WORN[k] = worn_now
            PH[k] = st["pi"]
            IMP[k] = imp_now

            # ---- integrate
            v = [v[0] + ax_ * dt, v[1] + ay_ * dt, v[2] + az_ * dt]
            if ptype in ("tumble", "slide"):
                v[2] = 0.0
            if ptype == "rest" and not active:
                v[0] = v[1] = 0.0          # leftover slide creep (< 2 cm/s, see "stopped")
            p = [p[0] + v[0] * dt, p[1] + v[1] * dt, p[2] + v[2] * dt]
            if ptype in ("tumble", "slide"):
                p[2] = self.ground_z
            elif ptype == "rest" and abs(v[2]) < 1e-4 and abs(p[2] - self.ground_z) < 1e-5:
                v[2], p[2] = 0.0, self.ground_z   # settled
            q = quat_normalize(quat_mul(q, quat_exp(wx, wy, wz, dt)))

            # ---- end conditions evaluated on the new state
            until = ph.get("until", "ground" if ptype == "freefall" else ("stopped" if ptype == "slide" else None))
            if until == "ground" and st["landing_until"] is None and p[2] <= self.ground_z and v[2] < 0:
                spec = dict(ph.get("end_impact") or {"restitution": 0.0, "duration_ms": 10.0})
                spec.setdefault("frame", "world")
                pl = add_pulse(spec, t + dt, landing=True)
                st["landing_until"] = t + dt + pl["T"]
            elif until == "stopped" and math.hypot(v[0], v[1]) < 0.02 and st["landing_until"] is None:
                v = [0.0, 0.0, 0.0]
                if st["pi"] + 1 < len(phases):
                    start_phase(st["pi"] + 1, k + 1, t + dt)
                else:
                    phases.append({"type": "rest", "worn": ph.get("worn", self.default_worn)})
                    names.append(f"{len(phases) - 1}:rest")
                    start_phase(len(phases) - 1, k + 1, t + dt)

        t = np.arange(n) * dt
        alpha = np.gradient(WB, dt, axis=0)
        a_b = world_to_body(Q, AW)
        for c in contacts:
            c.t1 = min(c.t1, t[-1] + dt)
        return Truth(self.fs, t, Q, P, V, AW, a_b, WB, alpha, WORN, PH, IMP, names, contacts, impacts)


def simulate_truth(scn: dict) -> Truth:
    return Engine(scn).run()


def pulse_location_az_el(pl: dict) -> tuple:
    return az_el_from_unit(pl["location"])
