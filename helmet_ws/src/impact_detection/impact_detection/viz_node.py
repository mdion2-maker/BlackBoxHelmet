"""demo_viz node: RViz markers for the live demo (display only, changes nothing).

  /demo/markers  visualization_msgs/MarkerArray, head frame + world frame
    helmet shell     green = normal, orange = moderate, red = severe, grey = rejected (fades back)
    FSR sensors      small spheres, brighter / larger with live pressure
    detector impact  red arrow into the shell at the IMU-estimated contact point
    Maggie impact    blue sphere at helmet_impact's /impact/location (fitted, one per hit);
                     falls back to the /helmet/impacts centroid if that topic is silent
    status text      event, severity, HIC15 / BrIC, EMS countdown
    trail            head path in the world (from /ground_truth/pose)
"""
from __future__ import annotations

import json
import math
from collections import deque

import rclpy
from geometry_msgs.msg import Point, PointStamped, PoseStamped
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, QoSProfile, ReliabilityPolicy
from std_msgs.msg import ColorRGBA, String
from visualization_msgs.msg import Marker, MarkerArray

from helmet_msgs.msg import EmsAlert, FsrArray, FsrLayout

from .ros_util import spin

COLORS = {"normal": (0.2, 0.8, 0.3), "low": (0.9, 0.9, 0.2), "moderate": (1.0, 0.55, 0.0),
          "severe": (0.9, 0.1, 0.1), "rejected": (0.55, 0.55, 0.55)}


def rgba(c, a=1.0):
    return ColorRGBA(r=float(c[0]), g=float(c[1]), b=float(c[2]), a=float(a))


class DemoViz(Node):
    def __init__(self):
        super().__init__("demo_viz")
        p = self.declare_parameter
        self.r = float(p("shell_radius_m", 0.12).value)
        self.head = p("head_frame", "head").value
        self.world = p("world_frame", "world").value
        self.hold_s = float(p("hold_s", 6.0).value)
        latched = QoSProfile(depth=1, reliability=ReliabilityPolicy.RELIABLE, durability=DurabilityPolicy.TRANSIENT_LOCAL)
        self.layout = None
        self.fsr = None
        self.base = None
        self.peak = None            # per-sensor peak-hold of force above baseline (N)
        self._t_fsr = None
        self.event = None           # (time, event dict)
        self.maggie = None          # (time, location)
        self.alert = None
        self.trail = deque(maxlen=2000)
        self._k = 0
        self.create_subscription(FsrLayout, "/fsr/layout", self._layout, latched)
        self.create_subscription(FsrArray, "/fsr/array", self._fsr, 50)
        self.create_subscription(String, "/impact/event_json", self._event, 20)
        self.create_subscription(EmsAlert, "/alert/ems", self._alert, 20)
        self.create_subscription(PoseStamped, "/ground_truth/pose", self._pose, 50)
        try:
            from helmet_msgs.msg import ImpactArray
            self.create_subscription(ImpactArray, "/helmet/impacts", self._maggie, 50)
        except ImportError:
            pass
        # Maggie's per-hit location (unit vector, least-squares fit) -- preferred when present
        self._maggie_fit_t = -1e9
        self.create_subscription(PointStamped, "/impact/location", self._maggie_fit, 20)
        self.pub = self.create_publisher(MarkerArray, "/demo/markers", 10)
        self.create_timer(1.0 / 30.0, self._draw)

    # ---- inputs
    def _now(self):
        return self.get_clock().now().nanoseconds * 1e-9

    def _layout(self, m):
        self.layout = [(q.x, q.y, q.z) for q in m.position]

    def _fsr(self, m):
        # 1 kHz in, 30 Hz drawing: keep a decaying peak so a 10 ms hit stays visible ~1 s
        f = list(m.force)
        t = m.header.stamp.sec + m.header.stamp.nanosec * 1e-9
        if self.base is None or len(self.base) != len(f):
            self.base, self.peak, self._t_fsr = list(f), [0.0] * len(f), t
        dt = max(0.0, t - self._t_fsr)
        self._t_fsr = t
        decay = math.exp(-dt / 0.7)
        for i, v in enumerate(f):
            df = max(0.0, v - self.base[i])
            self.peak[i] = max(self.peak[i] * decay, df)
            if df < 20.0:  # follow the slowly changing worn baseline between hits
                self.base[i] += 0.001 * (v - self.base[i])
        self.fsr = f

    def _event(self, m):
        self.event = (self._now(), json.loads(m.data))

    def _alert(self, m):
        self.alert = (self._now(), m)

    def _maggie_fit(self, m):
        p = m.point
        self._maggie_fit_t = self._now()
        self.maggie = (self._maggie_fit_t, (p.x * self.r, p.y * self.r, p.z * self.r))

    def _maggie(self, m):
        if self._now() - self._maggie_fit_t < self.hold_s:
            return                      # a fitted per-hit location is showing; keep it
        if m.impacts:
            best = max(m.impacts, key=lambda i: i.magnitude_n)
            self.maggie = (self._now(), (best.location.x, best.location.y, best.location.z))

    def _pose(self, m):
        self._k += 1
        if self._k % 5 == 0:
            self.trail.append(m.pose.position)

    # ---- drawing
    def _marker(self, mid, mtype, frame, ns):
        mk = Marker()
        mk.header.frame_id = frame
        mk.header.stamp = rclpy.time.Time().to_msg()  # latest TF
        mk.ns, mk.id, mk.type, mk.action = ns, mid, mtype, Marker.ADD
        mk.pose.orientation.w = 1.0
        return mk

    def _draw(self):
        now = self._now()
        arr = MarkerArray()
        status, text = "normal", "monitoring"
        ev = None
        pending = bool(self.alert and self.alert[1].status == "PENDING")
        dispatched = bool(self.alert and self.alert[1].status == "DISPATCHED")
        if self.event and (now - self.event[0] < self.hold_s or pending or dispatched):
            ev = self.event[1]
            status = "rejected" if ev["rejected"] else ev["severity_label"]
            if ev["rejected"]:
                text = f"REJECTED: {', '.join(ev['rejection_reasons'])}  ({ev['classification']})"
            else:
                text = (f"IMPACT: {ev['severity_label'].upper()}\n{ev['peak_linear_accel_g']:.0f} g  "
                        f"HIC15 {ev['hic15']:.0f}  BrIC {ev['bric']:.2f}\n{ev['n_hits']} hit(s), {ev['stage']}")
        if self.alert:
            a = self.alert[1]
            if a.status == "PENDING":
                left = max(0.0, a.countdown_s - (now - self.alert[0]))
                text += f"\nEMS: calling in {left:.0f} s (cancel?)"
                status = "severe" if a.severity_label == "severe" else status
            else:
                text += f"\nEMS {a.status}" + (f" - rider {a.posture}" if a.status == "DISPATCHED" else "")
                if a.status == "DISPATCHED":
                    status = "severe" if a.severity_label == "severe" else "moderate"

        shell = self._marker(0, Marker.SPHERE, self.head, "shell")
        shell.scale.x = shell.scale.y = shell.scale.z = 2 * self.r
        shell.color = rgba(COLORS.get(status, COLORS["normal"]), 0.35)
        arr.markers.append(shell)

        if self.layout and self.fsr:
            for i, (x, y, z) in enumerate(self.layout):
                df = self.peak[i] if self.peak else 0.0
                level = min(1.0, math.log10(1.0 + df) / 3.0)  # 1 N .. 1 kN
                mk = self._marker(i, Marker.SPHERE, self.head, "fsr")
                mk.pose.position = Point(x=x * self.r, y=y * self.r, z=z * self.r)
                mk.scale.x = mk.scale.y = mk.scale.z = 0.015 + 0.03 * level
                mk.color = rgba((0.2 + 0.8 * level, 0.2 * (1 - level), 1.0 - level), 0.9)
                arr.markers.append(mk)

        arrow = self._marker(0, Marker.ARROW, self.head, "detector_impact")
        recent = self.event and now - self.event[0] < self.hold_s
        if ev and recent and not ev["rejected"] and any(ev["location_estimate"]):
            lx, ly, lz = ev["location_estimate"]
            n = math.sqrt(lx * lx + ly * ly + lz * lz) or 1.0
            ux, uy, uz = lx / n, ly / n, lz / n
            arrow.points = [Point(x=ux * self.r * 2.2, y=uy * self.r * 2.2, z=uz * self.r * 2.2),
                            Point(x=ux * self.r, y=uy * self.r, z=uz * self.r)]
            arrow.scale.x, arrow.scale.y, arrow.scale.z = 0.02, 0.04, 0.05
            arrow.color = rgba((0.9, 0.1, 0.1))
        else:
            arrow.action = Marker.DELETE
        arr.markers.append(arrow)

        mg = self._marker(0, Marker.SPHERE, self.head, "maggie_impact")
        if self.maggie and now - self.maggie[0] < self.hold_s:
            x, y, z = self.maggie[1]
            mg.pose.position = Point(x=x, y=y, z=z)
            mg.scale.x = mg.scale.y = mg.scale.z = 0.04
            mg.color = rgba((0.1, 0.4, 1.0))
        else:
            mg.action = Marker.DELETE
        arr.markers.append(mg)

        lines = text.split("\n")
        col = rgba(COLORS.get(status, COLORS["normal"]) if status != "normal" else (1, 1, 1))
        for i in range(6):  # fixed slots so stale lines get deleted
            label = self._marker(i, Marker.TEXT_VIEW_FACING, self.head, "status")
            if i < len(lines):
                label.pose.position.z = self.r * 2.0 + 0.045 * (len(lines) - 1 - i)
                label.scale.z = 0.035 if i == 0 else 0.026
                # RViz spreads words far apart at plain spaces; non-breaking spaces render tight
                label.text = lines[i].replace(" ", "\u00a0")
                label.color = col
            else:
                label.action = Marker.DELETE
            arr.markers.append(label)

        if len(self.trail) > 1:
            tr = self._marker(0, Marker.LINE_STRIP, self.world, "trail")
            tr.points = list(self.trail)
            tr.scale.x = 0.008
            tr.color = rgba((0.6, 0.6, 1.0), 0.8)
            arr.markers.append(tr)
        self.pub.publish(arr)


def main(args=None):
    rclpy.init(args=args)
    node = DemoViz()
    try:
        spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == "__main__":
    main()
