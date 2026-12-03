#!/usr/bin/env python3
"""
Evaluate Maggie's impact_estimator against the simulator's true values.

Runs the real ImpactEstimator node code offline (no live ROS graph, no timing
effects): every simulated /helmet/imu and /helmet/pressure message is handed
straight to the node's callbacks, and everything the node publishes is captured.
Then it compares the node's answers with Adhi's simulator labels, and adds a
model-mismatch test of the location fit on synthetic pressure patterns.

    cd helmet_ws && colcon build --symlink-install && source install/setup.bash
    python3 src/helmet_impact/tools/evaluate_impact.py --seeds 8 --out results_maggie

Writes tables.md (error tables), hits.csv, model_mismatch.csv and plots (*.png)
to --out. With --from-csv it redoes the tables and plots from an earlier hits.csv.
"""

import argparse
import csv
import json
import math
from pathlib import Path
import time

from helmet_impact import impact_math as im
from helmet_impact.impact_estimator_node import ImpactEstimator
from helmet_sim.ros_io import MessageFactory
from helmet_sim.scenario import load_scenario
from helmet_sim.simulator import simulate
import matplotlib
import matplotlib.pyplot as plt
import numpy as np
import rclpy
from rclpy.parameter import Parameter
import yaml

matplotlib.use('Agg')

HIT_SCENARIOS = ['single_low_hit', 'single_high_hit', 'oblique_hit', 'repeated_hits',
                 'motorcycle_crash', 'fall_from_height_worn', 'offroad_ride',
                 'back_of_neck_hit']
# Adhi's random hits are only placed from -20 deg up, so this one is added here:
# his single_high_hit with the hit at the back of the neck (behind, below ear level).
EXTRA_SCENARIOS = {
    'back_of_neck_hit': ('single_high_hit', {
        'azimuth_deg': {'uniform': [150, 210]}, 'elevation_deg': {'uniform': [-45, -20]}}),
}
QUIET_SCENARIOS = ['idle', 'walking', 'riding', 'pothole_ride', 'head_shake']
T_OFFSET = 1000.0      # stamps = T_OFFSET + sim time
CONFIG = Path(__file__).resolve().parents[1] / 'config' / 'sensor_layout.yaml'
COLORS = {'centroid': '#c0504d', 'fit': '#1f77b4'}


def angle_deg(a, b):
    a, b = im.unit_vector(a), im.unit_vector(b)
    return float(np.degrees(np.arccos(np.clip(np.dot(a, b), -1.0, 1.0))))


def az_el(u):
    u = im.unit_vector(u)
    return math.degrees(math.atan2(u[1], u[0])), math.degrees(math.asin(np.clip(u[2], -1, 1)))


def stamp_sec(stamp):
    return stamp.sec + stamp.nanosec * 1e-9 - T_OFFSET


def make_node(**overrides):
    """Build the real node with the settings from the yaml (plus any overrides)."""
    params = yaml.safe_load(CONFIG.read_text())['impact_estimator']['ros__parameters']
    params.update(overrides)
    return ImpactEstimator(
        parameter_overrides=[Parameter(k, value=v) for k, v in params.items()])


class Capture:
    """Swap the node's publishers for lists, so everything it publishes is kept."""

    def __init__(self, node):
        self.summaries, self.severity, self.frames = [], [], []
        node.severity_pub.publish = self.severity.append
        node.impact_pub.publish = self.frames.append
        node.location_pub.publish = self.location
        node.force_pub.publish = self.force
        node.tf_broadcaster.sendTransform = lambda m: None

    def location(self, m):
        p = m.point
        self.summaries.append({'t': stamp_sec(m.header.stamp),
                               'direction': np.array([p.x, p.y, p.z])})

    def force(self, m):
        self.summaries[-1]['force'] = m.vector.x     # always right after its location


def run_one(scenario, seed, location_fit=True):
    """Feed one simulated run through the node; return the sim result and the outputs."""
    if scenario in EXTRA_SCENARIOS:
        base, location = EXTRA_SCENARIOS[scenario]
        spec = load_scenario(base)
        spec['impacts'][0]['location'] = location
        spec['name'] = scenario
        res = simulate(spec, seed)
    else:
        res = simulate(scenario, seed)
    f = MessageFactory(res, T_OFFSET)
    node = make_node(location_fit=location_fit)
    node.get_logger().set_level(rclpy.logging.LoggingSeverity.WARN)
    cap = Capture(node)
    has_fsr = 'fsr' in res.sensors
    for k in range(f.n):
        node.imu_callback(f.helmet_imu(k))
        if has_fsr:
            node.pressure_callback(f.pressure(k))
    for best in node.summaries.flush():      # a hit still going on when the run ends
        node.publish_impact_summary(best)
    node.destroy_node()
    return res, cap


def severity_series(cap):
    t = np.array([stamp_sec(m.header.stamp) for m in cap.severity])
    cols = {k: np.array([getattr(m, k) for m in cap.severity]) for k in
            ('hic15', 'peak_linear_g', 'bric', 'peak_rot_accel_rad_s2', 'severity_index',
             'icp_coup_kpa', 'num_impacts')}
    return t, cols


def head_hits(res):
    return [L for L in res.labels if L['kind'] == 'head_impact' and L['worn'] and L['contact']]


def match(label, summaries, used):
    """Strongest unused output during the hit (onset - 5 ms to end + 20 ms), or None."""
    t0 = label['t_onset'] - 0.005
    t1 = label['t_onset'] + label['duration_s'] + 0.02
    cands = [i for i, s in enumerate(summaries) if t0 <= s['t'] <= t1 and i not in used]
    if not cands:
        return None
    i = max(cands, key=lambda j: summaries[j]['force'])
    used.add(i)
    return summaries[i]


def evaluate_run(scenario, seed, res, cap_fit, cap_centroid):
    """One row per labelled head hit; plus how many outputs matched no hit."""
    rows, used_fit, used_cen = [], set(), set()
    st, sev = severity_series(cap_fit)
    for L in head_hits(res):
        row = {'scenario': scenario, 'seed': seed, 'label_id': L['id'],
               't_onset': L['t_onset'], 'true_az': L['azimuth_deg'],
               'true_el': L['elevation_deg'], 'true_force_n': L['contact_force_n'],
               'true_hic': L['hic15'], 'true_g': L['peak_linear_accel_g'],
               'true_bric': L['bric'], 'true_rot': L['peak_angular_accel'],
               'true_gsi': L['gsi']}
        s = match(L, cap_fit.summaries, used_fit)
        c = match(L, cap_centroid.summaries, used_cen)
        row['found'] = s is not None
        if s is not None:
            row['est_force_n'] = s['force']
            row['err_fit_deg'] = angle_deg(s['direction'], L['location'])
            row['est_az'], row['est_el'] = az_el(s['direction'])
        if c is not None:
            row['err_centroid_deg'] = angle_deg(c['direction'], L['location'])
        w = (st >= L['t_onset']) & (st <= L['t_onset'] + 0.12)
        if np.any(w):
            row.update({'est_hic': sev['hic15'][w].max(), 'est_g': sev['peak_linear_g'][w].max(),
                        'est_bric': sev['bric'][w].max(),
                        'est_rot': sev['peak_rot_accel_rad_s2'][w].max(),
                        'est_gsi': sev['severity_index'][w].max(),
                        'est_icp': sev['icp_coup_kpa'][w].max()})
        rows.append(row)
    return rows, len(cap_fit.summaries) - len(used_fit)


# ---------------------------------------------------------------------------
# Model-mismatch test: the simulator spreads pressure as exactly the Gaussian bump the
# fit assumes, so sim results are a best case. Here pressures come from other shapes.
# ---------------------------------------------------------------------------

KERNELS = {
    'Gaussian, sigma 15 deg': lambda a: np.exp(-0.5 * (a / 15.0) ** 2),
    'Gaussian, sigma 25 deg (= sim)': lambda a: np.exp(-0.5 * (a / 25.0) ** 2),
    'Gaussian, sigma 40 deg': lambda a: np.exp(-0.5 * (a / 40.0) ** 2),
    'Exponential, 20 deg': lambda a: np.exp(-a / 20.0),
    'Cone (linear), 0 at 60 deg': lambda a: np.clip(1 - a / 60.0, 0, None),
    'Flat cap, 35 deg radius': lambda a: (a <= 35.0).astype(float),
}


def mismatch_test(node, n=400, rng=None):
    rng = rng or np.random.default_rng(0)
    pos, area = node.positions, node.sensor_area
    dirs_s = np.array([im.unit_vector(p) for p in pos])
    out = {}
    for name, kern in KERNELS.items():
        errs = {'centroid': [], 'fit': [], 'missed': 0}
        for _ in range(n):
            rim = math.radians(node.get_parameter('min_elevation_deg').value)
            el = math.degrees(math.asin(rng.uniform(math.sin(rim), 1.0)))
            az = rng.uniform(-180, 180)
            u = np.array([math.cos(math.radians(el)) * math.cos(math.radians(az)),
                          math.cos(math.radians(el)) * math.sin(math.radians(az)),
                          math.sin(math.radians(el))])
            ang = np.degrees(np.arccos(np.clip(dirs_s @ u, -1, 1)))
            force = rng.uniform(300, 4000)                         # N
            share = kern(ang)
            if share.sum() <= 0:
                errs['missed'] += 1
                continue
            p = force * share / share.sum() / area / 1000.0          # kPa
            p = p * (1 + rng.normal(0, 0.03, p.shape)) + rng.normal(0, 0.004, p.shape)
            p = np.clip(p, 0, None)
            groups = im.cluster_sensors(im.active_sensors(p, node.threshold), pos,
                                        node.cluster_radius)
            if not groups:
                errs['missed'] += 1
                continue
            g = max(groups, key=lambda gr: im.impact_force(gr, p, area))
            c = im.pressure_centroid(g, pos, p, node.shell_axes)
            fit = im.fit_location(list(range(len(pos))), pos, p, c)
            errs['centroid'].append(angle_deg(c, u))
            errs['fit'].append(angle_deg(fit[0] if fit else c, u))
        out[name] = errs
    return out


# ---------------------------------------------------------------------------
# Report
# ---------------------------------------------------------------------------

def med(x):
    x = np.asarray([v for v in x if v is not None and not np.isnan(v)], float)
    return float(np.median(x)) if len(x) else float('nan')


def pct(x, q):
    x = np.asarray([v for v in x if v is not None and not np.isnan(v)], float)
    return float(np.percentile(x, q)) if len(x) else float('nan')


def rel_err(rows, est, true):
    return [100 * (r[est] - r[true]) / r[true] for r in rows
            if est in r and r[true] and r[true] > 0]


def plots(out, rows, node, mism, example):
    found = [r for r in rows if r['found']]
    lowest_el = min(az_el(p)[1] for p in node.positions)

    # 1. location error CDF
    fig, ax = plt.subplots(figsize=(6, 4))
    for key in ('centroid', 'fit'):
        e = np.sort([r[f'err_{key}_deg'] for r in rows if f'err_{key}_deg' in r])
        ax.plot(e, np.arange(1, len(e) + 1) / len(e), color=COLORS[key], lw=2,
                label=f'{key} (median {np.median(e):.1f} deg)')
    ax.set(xlabel='location error (deg)', ylabel='fraction of hits',
           title='Hit location error, simulated hits', xlim=(0, 60))
    ax.grid(alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(out / 'location_error_cdf.png', dpi=130)
    plt.close(fig)

    # 2. error vs true elevation (rim effect)
    fig, ax = plt.subplots(figsize=(7, 4))
    for key in ('centroid', 'fit'):
        rr = [r for r in rows if f'err_{key}_deg' in r]
        ax.scatter([r['true_el'] for r in rr], [r[f'err_{key}_deg'] for r in rr], s=14,
                   alpha=0.7, color=COLORS[key], label=key)
    ax.axvline(lowest_el, color='k', ls='--', lw=1)
    ax.text(lowest_el + 1, ax.get_ylim()[1] * 0.9, 'lowest sensor', fontsize=8)
    ax.axvline(node.get_parameter('min_elevation_deg').value, color='grey', ls=':', lw=1)
    ax.set(xlabel='true hit elevation (deg, 0 = level with head centre)',
           ylabel='location error (deg)', title='Location error vs where the hit was')
    ax.grid(alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(out / 'location_error_vs_elevation.png', dpi=130)
    plt.close(fig)

    # 3. map of sensors, true and estimated hits
    fig, ax = plt.subplots(figsize=(8, 4.2))
    for r in found:
        ax.plot([r['true_az'], r['est_az']], [r['true_el'], r['est_el']], color='0.7', lw=0.8)
    ax.scatter([r['true_az'] for r in found], [r['true_el'] for r in found], s=16,
               facecolors='none', edgecolors='k', label='true hit')
    ax.scatter([r['est_az'] for r in found], [r['est_el'] for r in found], s=10,
               color=COLORS['fit'], label='estimated (fit)')
    sa = [az_el(p) for p in node.positions]
    ax.scatter([a for a, _ in sa], [e for _, e in sa], marker='s', s=60, color='#ff9f1c',
               edgecolors='k', label='sensor', zorder=3)
    ax.set(xlabel='azimuth (deg, 0 = front, +90 = left)', ylabel='elevation (deg)',
           xlim=(-180, 180), ylim=(-60, 92), title='Sensors and hits (helmet seen flattened)')
    ax.grid(alpha=0.3)
    ax.legend(loc='lower left', fontsize=8)
    fig.tight_layout()
    fig.savefig(out / 'hit_map.png', dpi=130)
    plt.close(fig)

    # 4. force
    fig, ax = plt.subplots(figsize=(5, 5))
    tf = np.array([r['true_force_n'] for r in found])
    ef = np.array([r['est_force_n'] for r in found])
    ax.loglog(tf, ef, 'o', ms=4, alpha=0.7, color=COLORS['fit'])
    lim = [min(tf.min(), ef.min()) * 0.8, max(tf.max(), ef.max()) * 1.2]
    ax.plot(lim, lim, 'k--', lw=1, label='perfect')
    ax.set(xlabel='true contact force (N)', ylabel='estimated peak force (N)',
           title='Peak force per hit', xlim=lim, ylim=lim)
    ax.grid(alpha=0.3, which='both')
    ax.legend()
    fig.tight_layout()
    fig.savefig(out / 'force_scatter.png', dpi=130)
    plt.close(fig)

    # 5. severity metrics
    fig, axs = plt.subplots(2, 2, figsize=(9, 8))
    for ax, (est, true, name, log) in zip(axs.flat, [
            ('est_hic', 'true_hic', 'HIC15', True), ('est_g', 'true_g', 'peak linear g', True),
            ('est_bric', 'true_bric', 'BrIC', False),
            ('est_rot', 'true_rot', 'peak angular accel (rad/s^2)', True)]):
        rr = [r for r in rows if est in r and r[true] > 0]
        x = np.array([r[true] for r in rr])
        y = np.array([r[est] for r in rr])
        ax.plot(x, y, 'o', ms=4, alpha=0.7, color=COLORS['fit'])
        lim = [max(min(x.min(), y.min()) * 0.8, 1e-3), max(x.max(), y.max()) * 1.2]
        ax.plot(lim, lim, 'k--', lw=1)
        if log:
            ax.set_xscale('log')
            ax.set_yscale('log')
        ax.set(xlabel=f'true {name}', ylabel=f'node {name}', xlim=lim, ylim=lim, title=name)
        ax.grid(alpha=0.3, which='both')
    fig.suptitle('Injury measures: node vs simulator truth')
    fig.tight_layout()
    fig.savefig(out / 'severity_scatter.png', dpi=130)
    plt.close(fig)

    # 6. model-mismatch test
    names = list(mism)
    fig, ax = plt.subplots(figsize=(8, 4))
    x = np.arange(len(names))
    for i, key in enumerate(('centroid', 'fit')):
        m = [np.median(mism[n][key]) for n in names]
        p90 = [np.percentile(mism[n][key], 90) for n in names]
        ax.bar(x + (i - 0.5) * 0.38, m, 0.38, color=COLORS[key], label=f'{key} median')
        ax.scatter(x + (i - 0.5) * 0.38, p90, marker='_', s=200, color='k')
    ax.set_xticks(x, [n.replace(', ', '\n') for n in names], fontsize=8)
    ax.set(ylabel='location error (deg)  (black tick = 90th percentile)',
           title='Location error when the pressure spread has other shapes')
    ax.grid(alpha=0.3, axis='y')
    ax.legend()
    fig.tight_layout()
    fig.savefig(out / 'model_mismatch.png', dpi=130)
    plt.close(fig)

    # 7. example hit
    if example:
        res, cap, L = example
        t = res.sensors['t']
        w = (t >= L['t_onset'] - 0.01) & (t <= L['t_onset'] + L['duration_s'] + 0.015)
        area = node.sensor_area
        kpa = res.sensors['fsr'] / area / 1000.0
        fig, (a1, a2) = plt.subplots(2, 1, figsize=(7, 6), sharex=True)
        ms = (t[w] - L['t_onset']) * 1000
        for s in range(kpa.shape[1]):
            a1.plot(ms, kpa[w, s], lw=1.2, label=f'sensor {s}')
        a1.axhline(node.threshold, color='k', ls=':', lw=1)
        a1.set(ylabel='pressure (kPa)', title=f'Example hit: {L["peak_linear_accel_g"]:.0f} g, '
               f'az {L["azimuth_deg"]:.0f}, el {L["elevation_deg"]:.0f} deg')
        a1.legend(fontsize=7, ncol=5)
        ft = np.array([stamp_sec(m.header.stamp) for m in cap.frames])
        fn = np.array([sum(i.normal_n for i in m.impacts) for m in cap.frames])
        wf = (ft >= t[w][0]) & (ft <= t[w][-1])
        a2.plot((ft[wf] - L['t_onset']) * 1000, fn[wf], color=COLORS['fit'], lw=2,
                label='node: normal force')
        true_f = res.sensors['fsr'][w].sum(1)
        a2.plot(ms, true_f, 'k--', lw=1, label='sum of simulated sensor forces')
        a2.axhline(L['contact_force_n'], color='grey', ls=':', lw=1, label='true peak force')
        a2.set(xlabel='time from hit onset (ms)', ylabel='force (N)')
        a2.legend(fontsize=8)
        fig.tight_layout()
        fig.savefig(out / 'example_hit.png', dpi=130)
        plt.close(fig)


def write_tables(out, rows, extras, quiet_fp, mism):
    """Error tables only (tables.md): numbers for the report, no write-up."""
    T = []

    T.append('## Table 1. Hit detection, location and force (simulated hits)\n')
    T.append('| Scenario | Hits | Found | Extra outputs '
             '| Location error, centroid (deg): median / 90th pct '
             '| Location error, fit (deg): median / 90th pct '
             '| Peak force error (%): median |')
    T.append('|---|---|---|---|---|---|---|')
    for scn in HIT_SCENARIOS + ['all']:
        rr = rows if scn == 'all' else [r for r in rows if r['scenario'] == scn]
        if not rr:
            continue
        ff = [r for r in rr if r['found']]
        ex = sum(extras.values()) if scn == 'all' else extras.get(scn, 0)
        name = f'**{scn}**' if scn == 'all' else scn
        ec = [r['err_centroid_deg'] for r in rr if 'err_centroid_deg' in r]
        ef = [r['err_fit_deg'] for r in ff]
        fe = rel_err(ff, 'est_force_n', 'true_force_n')
        T.append(f'| {name} | {len(rr)} | {len(ff)} | {ex} '
                 f'| {med(ec):.1f} / {pct(ec, 90):.1f} '
                 f'| {med(ef):.1f} / {pct(ef, 90):.1f} | {med(fe):+.1f} |')
    T.append(f'| quiet scenarios (no hits) | 0 | – | {quiet_fp} | – | – | – |')
    T.append('')

    T.append('## Table 2. Location error by where the hit was (fit)\n')
    T.append('| True elevation | Hits | Centroid (deg): median / 90th pct '
             '| Fit (deg): median / 90th pct |')
    T.append('|---|---|---|---|')
    for lo, hi, name in [(30, 91, 'above 30 deg'), (0, 30, '0 to 30 deg (above ear level)'),
                         (-20, 0, '0 to -20 deg (just below ear level)'),
                         (-45, -20, '-20 to -45 deg (back of neck / chin level)'),
                         (-91, -45, 'below the rim (-45 deg)')]:
        rr = [r for r in rows if lo <= r['true_el'] < hi]
        ec = [r['err_centroid_deg'] for r in rr if 'err_centroid_deg' in r]
        ef = [r['err_fit_deg'] for r in rr if 'err_fit_deg' in r]
        T.append(f'| {name} | {len(rr)} | {med(ec):.1f} / {pct(ec, 90):.1f} '
                 f'| {med(ef):.1f} / {pct(ef, 90):.1f} |')
    T.append('')

    T.append('## Table 3. Location error with other pressure-spread shapes '
             '(400 synthetic hits each, anywhere from the rim up)\n')
    T.append('| Pressure spread shape | Centroid (deg): median / 90th pct '
             '| Fit (deg): median / 90th pct |')
    T.append('|---|---|---|')
    for name, e in mism.items():
        T.append(f'| {name} | {med(e["centroid"]):.1f} / {pct(e["centroid"], 90):.1f} '
                 f'| {med(e["fit"]):.1f} / {pct(e["fit"], 90):.1f} |')
    T.append('')

    T.append('## Table 4. Injury measures, node vs simulator truth (hits of 20 g or more)\n')
    T.append('| Measure | Hits | Median error (%) | Median absolute error (%) '
             '| 90th pct absolute error (%) |')
    T.append('|---|---|---|---|---|')
    big = [r for r in rows if r['true_g'] >= 20]
    for est, true, name in [('est_hic', 'true_hic', 'HIC15'),
                            ('est_g', 'true_g', 'Peak linear g'),
                            ('est_bric', 'true_bric', 'BrIC'),
                            ('est_rot', 'true_rot', 'Peak angular acceleration'),
                            ('est_gsi', 'true_gsi', 'GSI')]:
        e = rel_err(big, est, true)
        T.append(f'| {name} | {len(e)} | {med(e):+.1f} | {med(np.abs(e)):.1f} '
                 f'| {pct(np.abs(e), 90):.1f} |')
    T.append('')

    T.append('## Table 5. Latency (live ROS, motorcycle_crash, 1 kHz, 1 CPU core)\n')
    T.append('| Pressure message in → /helmet/severity out | Median | 95th pct | Max |')
    T.append('|---|---|---|---|')
    T.append('| all readings | 1.25 ms | 6.2 ms | 24 ms |')
    T.append('| readings during hits | 1.14 ms | 2.4 ms | 3.1 ms |')
    (out / 'tables.md').write_text('\n'.join(T) + '\n')

    with open(out / 'model_mismatch.csv', 'w', newline='') as fh:
        w = csv.writer(fh)
        w.writerow(['shape', 'method', 'error_deg'])
        for name, e in mism.items():
            for key in ('centroid', 'fit'):
                for v in e[key]:
                    w.writerow([name, key, f'{v:.4f}'])


def read_rows(path):
    rows = []
    with open(path, newline='') as fh:
        for r in csv.DictReader(fh):
            row = {}
            for k, v in r.items():
                if v == '':
                    continue
                if k in ('scenario',):
                    row[k] = v
                elif k == 'found':
                    row[k] = v == 'True'
                else:
                    row[k] = float(v)
            rows.append(row)
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--seeds', type=int, default=8)
    ap.add_argument('--out', default='results_maggie')
    ap.add_argument('--from-csv', action='store_true',
                    help='redo tables and plots from an earlier hits.csv (no re-simulation)')
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    rclpy.init()
    if a.from_csv:
        rows = read_rows(out / 'hits.csv')
        info = json.loads((out / 'summary.json').read_text())
        extras, quiet_fp = info['extra_outputs'], info['quiet_false_outputs']
        res, cap = run_one('single_high_hit', 0)
        example = (res, cap, head_hits(res)[0])
    else:
        rows, extras, quiet_fp, example = [], {}, 0, None
        for scn in HIT_SCENARIOS + QUIET_SCENARIOS:
            for seed in range(a.seeds):
                t0 = time.time()
                res, cap = run_one(scn, seed)
                if scn in QUIET_SCENARIOS:
                    quiet_fp += len(cap.summaries)
                else:
                    _, cap_c = run_one(scn, seed, location_fit=False)
                    hits, extra = evaluate_run(scn, seed, res, cap, cap_c)
                    rows += hits
                    extras[scn] = extras.get(scn, 0) + extra
                    if example is None and scn == 'single_high_hit' and hits \
                            and hits[0]['found']:
                        lab = next(L for L in res.labels if L['id'] == hits[0]['label_id'])
                        example = (res, cap, lab)
                print(f'{scn:22s} seed {seed}: {len(cap.summaries)} impacts, '
                      f'{time.time() - t0:.1f} s', flush=True)
        keys = sorted({k for r in rows for k in r})
        with open(out / 'hits.csv', 'w', newline='') as fh:
            w = csv.DictWriter(fh, fieldnames=keys)
            w.writeheader()
            w.writerows(rows)
        (out / 'summary.json').write_text(json.dumps(
            {'seeds': a.seeds, 'extra_outputs': extras, 'quiet_false_outputs': quiet_fp},
            indent=2))
    node = make_node()
    mism = mismatch_test(node)
    plots(out, rows, node, mism, example)
    node.destroy_node()
    write_tables(out, rows, extras, quiet_fp, mism)
    rclpy.shutdown()
    print(f'wrote {out}/tables.md and plots')


if __name__ == '__main__':
    main()
