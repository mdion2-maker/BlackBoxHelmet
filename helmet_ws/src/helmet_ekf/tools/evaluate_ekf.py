"""Offline evaluation of the helmet EKF against simulator ground truth (no ROS needed).

Runs three filters on the same simulated IMU data, all through helmet_ekf.ekf.EkfRunner (the same
code the ROS node runs):
    dead reckoning (gyro only) | EKF, no gate | EKF, gated

    python3 tools/evaluate_ekf.py --scenario motorcycle_crash
    python3 tools/evaluate_ekf.py --scenario idle --duration 60
    python3 tools/evaluate_ekf.py --scenario walking --seed 3 --save results/walking_s3
    python3 tools/evaluate_ekf.py --scenario head_shake --no-cal          (skip set-down calibration)
    python3 tools/evaluate_ekf.py --scenario idle --ideal-accel           (no accel bias/scale error)
    python3 tools/evaluate_ekf.py --scenario idle --init accel            (initialise like the node)

Figures: <save>_tilt.png (tilt error of all three + |a| with gated spans) and <save>_axes.png
(per-axis orientation and gyro-bias error of the gated EKF with its +/-3 sigma, vs dead reckoning).
Without --save they're shown on screen.

Initialisation: by default the filters start from the true orientation plus ~0.5 deg of tilt error,
because the sim scenarios begin mid-motion (some with a 0.1-0.3 s startup transient), so there's no
still moment to initialise from; a real helmet initialises during the pre-ride set-down. Yaw is the
true initial yaw (there's no magnetometer: yaw is relative to the starting heading).
"""
from __future__ import annotations

import argparse
import os
import sys
from dataclasses import replace
from pathlib import Path

import numpy as np

PKG = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PKG))
from helmet_ekf.calibration import setdown_calibration, simulate_setdown  # noqa: E402
from helmet_ekf.ekf import G, EkfParams, EkfRunner, accel_gate  # noqa: E402
from helmet_ekf.quat import quat_conj, quat_Exp, quat_Log, quat_mul, quat_to_R, yaw_of  # noqa: E402


def find_src(arg):
    for c in [arg, os.environ.get("HELMET_SRC"), PKG.parent, "helmet_ws/src", "src"]:
        if c and (Path(c) / "helmet_sim" / "helmet_sim" / "simulator.py").exists():
            return Path(c).resolve()
    sys.exit("Can't find helmet_ws/src. Pass --src /path/to/BlackBoxHelmet/helmet_ws/src")


def load_run(src, scenario, seed, duration, ideal):
    sys.path[:0] = [str(src / "helmet_sim"), str(src / "impact_detection")]
    from helmet_sim.simulator import simulate
    ov = {}
    if duration:
        ov["duration_s"] = duration
    if ideal:
        ov["sensors"] = {"accel": {"bias_g": 0.0, "scale_error": 0.0}}
    res = simulate(scenario, seed=seed, overrides=ov or None)
    s, tr = res.sensors, res.truth_out
    name = f"{scenario} seed {seed}" + (" (ideal accel)" if ideal else "")
    return dict(t=s["t"], gyro=s["gyro"], accel=s["accel"], q_true=tr["q"], b_true=tr["gyro_bias"],
                meta=s["sensor_meta"], name=name)


def tilt_error_deg(q_hat, q_true):
    z = np.array([0.0, 0.0, 1.0])
    u, v = quat_to_R(q_true).T @ z, quat_to_R(q_hat).T @ z
    return np.degrees(np.arccos(np.clip(u @ v, -1.0, 1.0)))


def run(data, params, init, init_err):
    t, gyro, acc, q_true, b_true = data["t"], data["gyro"], data["accel"], data["q_true"], data["b_true"]
    n = t.size
    if init == "accel":
        # Yaw is unobservable without a magnetometer, so "world yaw" is just the starting heading.
        # Align that reference with the sim's frame so errors are comparable (evaluation only).
        params = replace(params, init_yaw_deg=float(np.degrees(yaw_of(q_true[0]))))
    r = EkfRunner(params)
    if init == "truth":
        r.initialize(quat_mul(q_true[0], quat_Exp(init_err)), t[0])
    out = dict(err=np.full((n, 3), np.nan), berr=np.full((n, 3), np.nan), sig=np.full((n, 6), np.nan),
               tilt=np.full(n, np.nan), gated=np.zeros(n, bool))
    for k in range(n):
        r.step(t[k], gyro[k], acc[k])
        if not r.initialized:
            continue
        out["err"][k] = quat_Log(quat_mul(quat_conj(r.q), q_true[k]))
        out["berr"][k] = b_true[k] - r.b
        out["sig"][k] = np.sqrt(np.clip(np.diag(r.P), 0, None))
        out["tilt"][k] = tilt_error_deg(r.q, q_true[k])
        out["gated"][k] = r.gated and params.mode == "gate"
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", help="BlackBoxHelmet/helmet_ws/src (auto-detected inside the repo)")
    ap.add_argument("--scenario", default="motorcycle_crash")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--duration", type=float)
    ap.add_argument("--no-cal", action="store_true", help="skip the set-down calibration")
    ap.add_argument("--ideal-accel", action="store_true")
    ap.add_argument("--init", choices=["truth", "accel"], default="truth")
    ap.add_argument("--surface-tilt-deg", type=float, default=1.0)
    ap.add_argument("--gate-threshold-g", type=float, default=0.1)
    ap.add_argument("--accel-motion", type=float, default=0.05, help="R motion term, m/s^2")
    ap.add_argument("--save", help="path prefix for figures (e.g. results/crash_s0)")
    a = ap.parse_args()

    data = load_run(find_src(a.src), a.scenario, a.seed, a.duration, a.ideal_accel)
    rng = np.random.default_rng(a.seed + 7919)
    base = EkfParams(gate_threshold_g=a.gate_threshold_g, accel_motion_mps2=a.accel_motion)
    if not a.no_cal:
        acc_A, acc_B, gyr, tilt = simulate_setdown(data["meta"], data["b_true"][0], rng, a.surface_tilt_deg)
        ba, bg = setdown_calibration(acc_A, acc_B, gyr)
        base = replace(base, accel_bias=ba, gyro_bias0=bg, gyro_bias0_std=1e-3)
        true_ba = np.array(data["meta"]["accel"]["bias_mps2"])
        print(f"Set-down calibration (surface off level by {tilt:.2f} deg): accel bias residual "
              f"{np.round(true_ba - ba, 3)} m/s^2, gyro bias residual "
              f"{np.round((data['b_true'][0] - bg) * 1e3, 2)} mrad/s")
        data["name"] += " (set-down cal)"
    init_err = np.radians(rng.normal(0.0, 0.5, 3)) * np.array([1, 1, 0])

    res = {m: run(data, replace(base, mode=m), a.init, init_err) for m in ("dr", "nogate", "gate")}
    t = data["t"]
    ok = ~np.isnan(res["gate"]["tilt"])
    late = ok & (t > t[0] + 0.25 * (t[-1] - t[0]))
    g = res["gate"]
    rms = np.degrees(np.sqrt(np.nanmean(g["err"][late] ** 2, axis=0)))
    inside = (np.abs(g["err"][ok]) <= 3 * g["sig"][ok, :3]).mean(0) * 100
    acc_cal = data["accel"] - base.accel_bias
    upd = np.arange(t.size) % base.accel_every == 0
    skipped = np.mean([not accel_gate(x, a.gate_threshold_g) for x in acc_cal[upd]]) * 100

    print(f"\n{data['name']}: {t[-1] - t[0]:.1f} s, gate {a.gate_threshold_g} g "
          f"({skipped:.0f}% of accel updates skipped), init from {a.init}")
    print(f"  {'':16s}{'tilt max':>10s}{'tilt final':>12s}{'total final':>13s}")
    for m, lab in (("dr", "dead reckoning"), ("nogate", "EKF no gate"), ("gate", "EKF gated")):
        r = res[m]
        tot = np.degrees(np.linalg.norm(r["err"][-1]))
        print(f"  {lab:16s}{np.nanmax(r['tilt']):9.1f}°{r['tilt'][-1]:11.2f}°{tot:12.2f}°")
    print(f"  gated EKF: error RMS (last 75%) x {rms[0]:.2f}  y {rms[1]:.2f}  z {rms[2]:.2f} deg, "
          f"inside +/-3 sigma x {inside[0]:.0f}% y {inside[1]:.0f}% z {inside[2]:.0f}%")

    import matplotlib
    if a.save:
        matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(2, 1, figsize=(11, 7), sharex=True, gridspec_kw={"height_ratios": [2, 1]})
    for axx in ax:
        axx.fill_between(t, 0, 1, where=g["gated"], transform=axx.get_xaxis_transform(),
                         color="C3", alpha=0.12, lw=0, label="accel update skipped (gate)")
    ax[0].plot(t, res["dr"]["tilt"], color="0.6", lw=1, label="dead reckoning")
    ax[0].plot(t, res["nogate"]["tilt"], color="C1", lw=1, label="EKF, no gate")
    ax[0].plot(t, g["tilt"], color="C0", lw=1.3, label="EKF, gated")
    ax[0].set_ylabel("tilt error [deg]")
    ax[0].set_yscale("symlog", linthresh=1.0)
    ax[0].legend(loc="upper left", fontsize=8)
    ax[0].set_title("Tilt error (roll/pitch part of the orientation error)")
    ax[1].plot(t, np.linalg.norm(acc_cal, axis=1) / G, lw=0.8, color="k")
    ax[1].axhline(1.0, color="0.5", lw=0.8, ls="--")
    ax[1].set_ylabel("|accel| [g]")
    ax[1].set_yscale("symlog", linthresh=2.0)
    ax[1].set_xlabel("t [s]")
    fig.suptitle(f"Helmet EKF: {data['name']}")
    fig.tight_layout()

    fig2, ax2 = plt.subplots(3, 2, figsize=(11, 7.5), sharex=True)
    dr = res["dr"]
    for i, c in enumerate("xyz"):
        ax2[i, 0].plot(t, np.degrees(dr["err"][:, i]), color="0.6", lw=1, label="dead reckoning")
        ax2[i, 0].plot(t, np.degrees(g["err"][:, i]), lw=1, label="EKF, gated")
        s = 3 * np.degrees(g["sig"][:, i])
        ax2[i, 0].fill_between(t, -s, s, color="C1", alpha=0.2, label="EKF +/-3 sigma")
        ax2[i, 1].plot(t, dr["berr"][:, i] * 1e3, color="0.6", lw=1)
        ax2[i, 1].plot(t, g["berr"][:, i] * 1e3, lw=1)
        s = 3 * g["sig"][:, i + 3] * 1e3
        ax2[i, 1].fill_between(t, -s, s, color="C1", alpha=0.2)
        ax2[i, 0].set_ylabel(f"d{c} [deg]")
        ax2[i, 1].set_ylabel(f"db_{c} [mrad/s]")
    ax2[0, 0].set_title("Orientation error (body frame; x~roll, y~pitch, z~yaw)")
    ax2[0, 1].set_title("Gyro bias error")
    ax2[0, 0].legend(loc="upper left", fontsize=8)
    for axx in ax2[-1]:
        axx.set_xlabel("t [s]")
    fig2.suptitle(f"Helmet EKF: {data['name']}")
    fig2.tight_layout()

    if a.save:
        Path(a.save).parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(f"{a.save}_tilt.png", dpi=120)
        fig2.savefig(f"{a.save}_axes.png", dpi=120)
        print(f"  plots -> {a.save}_tilt.png, {a.save}_axes.png")
    else:
        plt.show()


if __name__ == "__main__":
    main()
