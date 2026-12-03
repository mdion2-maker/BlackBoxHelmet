#!/usr/bin/env python3
"""
Make a video of a simulated run with the force vector at every hit.

The head moves, and at every hit the video pauses to show the force vector
(direction and magnitude) estimated by Maggie's impact_estimator. The head path
and orientation come from the simulator's ground truth; the pressure on each
sensor from the simulated sensors; the force arrows from the real node code (run
offline, as in evaluate_impact.py). Near each hit the video slows down, then
freezes on the hit's strongest moment with the arrow and its size in newtons. The
true contact point is marked with a black x for comparison.

    cd helmet_ws && colcon build --symlink-install && source install/setup.bash
    python3 src/helmet_impact/tools/make_force_video.py --scenario motorcycle_crash --seed 0
"""

import argparse
from pathlib import Path
import sys

import cv2
from helmet_impact import impact_math as im
import matplotlib
import matplotlib.pyplot as plt
import numpy as np
import rclpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import evaluate_impact as ev        # noqa: E402,I100  (same tools folder)

matplotlib.use('Agg')
R = 0.12                             # shell radius, m


def quat_matrix(w, x, y, z):
    """Head-to-world rotation matrix from a (w, x, y, z) quaternion."""
    return im.quat_to_matrix([x, y, z, w])


def frames_by_time(cap):
    """Per-reading impact messages, keyed by sim time."""
    out = {}
    for m in cap.frames:
        if m.impacts:
            out[round(ev.stamp_sec(m.header.stamp), 4)] = m
    return out


def build_timeline(t_all, hits, fps, speed, slow, slow_window, pause_s, lead_s):
    """List of (sim time, hit index or None) for every video frame."""
    t0 = max(t_all[0], (hits[0]['t'] if hits else t_all[0]) - lead_s)
    t1 = min(t_all[-1], (hits[-1]['t'] if hits else t_all[-1]) + 2.5)
    timeline, t = [], t0
    pending = list(range(len(hits)))
    while t <= t1:
        near = any(abs(t - hits[i]['t']) <= slow_window for i in range(len(hits)))
        step = (slow if near else speed) / fps
        # freeze on a hit's strongest reading
        while pending and hits[pending[0]]['t'] <= t + step:
            i = pending.pop(0)
            timeline.append((hits[i]['t'], None))
            timeline += [(hits[i]['t'], i)] * int(pause_s * fps)
        timeline.append((t, None))
        t += step
    return timeline


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--scenario', default='motorcycle_crash')
    ap.add_argument('--seed', type=int, default=0)
    ap.add_argument('--out', default=None)
    ap.add_argument('--fps', type=int, default=25)
    ap.add_argument('--speed', type=float, default=1.0, help='playback speed (1 = real time)')
    ap.add_argument('--slow', type=float, default=0.05, help='playback speed near a hit')
    ap.add_argument('--slow-window', type=float, default=0.04, help='s each side of a hit')
    ap.add_argument('--pause', type=float, default=3.0, help='s to freeze on each hit')
    ap.add_argument('--lead', type=float, default=3.0, help='s of movement before the first hit')
    a = ap.parse_args()
    out = Path(a.out or f'force_video_{a.scenario}_s{a.seed}.mp4')

    rclpy.init()
    res, cap = ev.run_one(a.scenario, a.seed)
    node = ev.make_node()
    positions = node.positions                       # sensor positions, head frame
    area = node.sensor_area
    node.destroy_node()
    rclpy.shutdown()

    tr = res.truth_out
    t_all, q_all, p_all = tr['t'], tr['q'], tr['p']
    phase, names = tr['phase'], tr['phase_names']
    kpa = res.sensors['fsr'] / area / 1000.0 if 'fsr' in res.sensors else None
    t_s = res.sensors['t']
    per_reading = frames_by_time(cap)
    labels = ev.head_hits(res)

    # each hit: node's location + force, and the force direction at that reading
    hits = []
    for s in cap.summaries:
        m = per_reading.get(round(s['t'], 4))
        d = None
        if m:
            best = max(m.impacts, key=lambda i: i.magnitude_n)
            d = np.array([best.direction.x, best.direction.y, best.direction.z])
        true = min(labels, key=lambda L: abs(L['t_onset'] - s['t']), default=None)
        if true is not None and abs(true['t_onset'] - s['t']) > 0.05:
            true = None
        hits.append({'t': s['t'], 'loc': s['direction'], 'force': s['force'],
                     'dir_world': d, 'true': true})

    timeline = build_timeline(t_all, hits, a.fps, a.speed, a.slow, a.slow_window, a.pause,
                              a.lead)
    print(f'{len(hits)} hits, {len(timeline)} frames ({len(timeline) / a.fps:.1f} s video)')

    fig = plt.figure(figsize=(9.6, 7.2), dpi=100)
    ax = fig.add_subplot(projection='3d')
    u, v = np.mgrid[0:2 * np.pi:24j, 0:np.pi:12j]
    sphere = np.stack([np.cos(u) * np.sin(v), np.sin(u) * np.sin(v), np.cos(v)], -1) * R
    writer = cv2.VideoWriter(str(out), cv2.VideoWriter_fourcc(*'avc1'), a.fps, (960, 720))
    cmap = plt.get_cmap('inferno')
    caption = fig.text(0.5, 0.95, '', ha='center', va='top', fontsize=12)
    fig.text(0.02, 0.02, 'red arrow = estimated force at the hit (helmet_impact), blue = live '
             'estimate, x = true contact point, blue stick = nose (facing direction), '
             'sensor colour/size = pressure', fontsize=8)
    last_img, last_key = None, None

    for t, hold in timeline:
        key = (round(t, 5), hold)
        if key == last_key:                           # frozen frame: reuse the picture
            writer.write(last_img)
            continue
        k = int(np.clip(np.searchsorted(t_all, t), 0, len(t_all) - 1))
        rot = quat_matrix(*q_all[k])
        pos = np.array(p_all[k])

        ax.cla()
        ax.set_proj_type('persp')
        ax.view_init(elev=18, azim=-55)
        span = 0.3
        ax.set(xlim=(pos[0] - span, pos[0] + span), ylim=(pos[1] - span, pos[1] + span),
               zlim=(max(pos[2] - span, -0.05), max(pos[2] - span, -0.05) + 2 * span))
        ax.set_box_aspect((1, 1, 1))
        ax.set_xlabel('x (m)')
        ax.set_ylabel('y (m)')
        ax.set_zlabel('z (m)')

        # ground and head path
        gx, gy = np.meshgrid(np.linspace(pos[0] - span, pos[0] + span, 7),
                             np.linspace(pos[1] - span, pos[1] + span, 7))
        ax.plot_wireframe(gx, gy, np.zeros_like(gx), color='0.8', lw=0.5)
        trail = p_all[max(0, k - 1500):k + 1]
        ax.plot(trail[:, 0], trail[:, 1], trail[:, 2], color='0.6', lw=1)

        # head: shell, face direction (nose), sensors coloured by pressure
        world = sphere @ rot.T + pos
        ax.plot_surface(world[..., 0], world[..., 1], world[..., 2], color='#f2d0b5',
                        alpha=0.25, linewidth=0)
        nose = pos + rot @ np.array([R * 1.35, 0, 0])
        ax.plot(*zip(pos + rot @ np.array([R, 0, 0]), nose), color='#1f4e9c', lw=5)
        ks = int(np.clip(np.searchsorted(t_s, t), 0, len(t_s) - 1))
        p_now = kpa[ks] if kpa is not None else np.zeros(len(positions))
        sp = positions @ rot.T + pos
        ax.scatter(sp[:, 0], sp[:, 1], sp[:, 2], s=30 + 4 * np.clip(p_now, 0, 60),
                   c=cmap(np.clip(np.log10(1 + p_now) / 2.5, 0, 1)), edgecolors='k',
                   depthshade=False)

        # force arrow: live while the node sees contact, big and labelled on a freeze
        m = per_reading.get(round(t_s[ks], 4))
        show = []
        if hold is not None:
            show.append((hits[hold], True))
        elif m:
            best = max(m.impacts, key=lambda i: i.magnitude_n)
            loc = im.unit_vector([best.location.x, best.location.y, best.location.z])
            d = np.array([best.direction.x, best.direction.y, best.direction.z])
            show.append(({'loc': loc, 'force': best.magnitude_n, 'dir_world': d,
                          'true': None}, False))
        for h, frozen in show:
            contact = pos + rot @ (h['loc'] * R)
            d = h['dir_world']
            if d is None or np.linalg.norm(d) == 0:
                d = -(rot @ h['loc'])
            length = np.clip(0.06 + 0.03 * h['force'] / 1000.0, 0.06, 0.35)
            tail = contact - d * length
            color = '#d62728' if frozen else '#1f77b4'
            ax.quiver(*tail, *(d * length), color=color, lw=3 if frozen else 2,
                      arrow_length_ratio=0.25)
            if frozen:
                ax.text(*(tail - d * 0.02), f'{h["force"]:,.0f} N', color=color,
                        fontsize=13, weight='bold')
                if h['true'] is not None:
                    tc = pos + rot @ (np.array(h['true']['location']) * R)
                    ax.scatter(*tc, marker='x', s=120, c='k', depthshade=False)

        # captions
        title = f't = {t:6.3f} s    phase: {str(names[int(phase[k])]).split(":")[-1]}'
        if hold is not None:
            h = hits[hold]
            az, el = ev.az_el(h['loc'])
            title += f'\nHIT {hold + 1}: peak force {h["force"]:,.0f} N, ' \
                     f'location az {az:+.0f} deg / el {el:+.0f} deg'
            if h['true'] is not None:
                title += f'   (true: {h["true"]["contact_force_n"]:,.0f} N, ' \
                         f'az {h["true"]["azimuth_deg"]:+.0f} / ' \
                         f'el {h["true"]["elevation_deg"]:+.0f})'
        elif any(abs(t - h['t']) <= a.slow_window for h in hits):
            title += f'    slow motion x{a.slow:g}'
        caption.set_text(title)

        fig.canvas.draw()
        img = np.asarray(fig.canvas.buffer_rgba())[..., :3]
        last_img = cv2.cvtColor(np.ascontiguousarray(img), cv2.COLOR_RGB2BGR)
        last_key = key
        writer.write(last_img)

    writer.release()
    print(f'wrote {out}')


if __name__ == '__main__':
    main()
