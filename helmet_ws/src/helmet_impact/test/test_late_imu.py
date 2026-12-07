# /helmet/imu and /helmet/pressure are separate topics, so under load the IMU reading for a
# moment can be processed after the pressure reading. /helmet/severity for each time stamp must
# then be the same as when everything arrives in order (Adhi's live test found HIC ~0).
import sys
from pathlib import Path

import numpy as np
import pytest

rclpy = pytest.importorskip('rclpy')
SRC = Path(__file__).resolve().parents[2]
for pkg in ('helmet_sim', 'impact_detection'):
    sys.path.insert(0, str(SRC / pkg))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
pytest.importorskip('helmet_sim.ros_io')


def _severity_by_stamp(lag):
    import evaluate_impact as ev
    from helmet_sim.ros_io import MessageFactory
    from helmet_sim.simulator import simulate
    f = MessageFactory(simulate('single_high_hit', 2), ev.T_OFFSET)
    node = ev.make_node()
    node.get_logger().set_level(rclpy.logging.LoggingSeverity.WARN)
    cap = ev.Capture(node)
    for k in range(f.n + lag):        # pressure k is processed before IMU k - lag
        if k < f.n:
            node.pressure_callback(f.pressure(k))
        if 0 <= k - lag < f.n:
            node.imu_callback(f.helmet_imu(k - lag))
    node.destroy_node()
    return {(m.header.stamp.sec, m.header.stamp.nanosec): m.hic15 for m in cap.severity}


def test_severity_unchanged_when_imu_is_late():
    if not rclpy.ok():
        rclpy.init()
    in_order = _severity_by_stamp(0)
    late = _severity_by_stamp(20)     # IMU 20 ms behind
    assert set(late) == set(in_order)
    assert max(in_order.values()) > 500
    worst = max(abs(late[k] - in_order[k]) for k in in_order)
    assert worst < 1e-6 * max(in_order.values())   # floating-point noise only
