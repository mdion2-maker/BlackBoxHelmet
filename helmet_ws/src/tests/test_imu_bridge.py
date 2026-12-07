import math

import pytest

pytest.importorskip("rclpy")
pytest.importorskip("helmet_msgs")
from impact_detection.imu_bridge_node import slerp  # noqa: E402


def test_slerp_endpoints_midpoint_and_short_path():
    q0 = [0.0, 0.0, 0.0, 1.0]
    q1 = [0.0, 0.0, math.sin(math.radians(45)), math.cos(math.radians(45))]  # 90 deg yaw
    assert slerp(q0, q1, 0.0) == pytest.approx(q0)
    assert slerp(q0, q1, 1.0) == pytest.approx(q1)
    mid = slerp(q0, q1, 0.5)  # 45 deg yaw
    assert mid == pytest.approx([0.0, 0.0, math.sin(math.radians(22.5)), math.cos(math.radians(22.5))])
    # -q is the same rotation: interpolation must not go the long way round
    neg = [-c for c in q1]
    assert abs(slerp(q0, neg, 0.5)[3]) == pytest.approx(math.cos(math.radians(22.5)))
