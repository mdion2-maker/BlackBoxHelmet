"""Black-box logger: on-change topics (/ekf/accel_gated) never hold up a crash log and keep
the value that was in force when the window starts."""
from collections import deque

import pytest

rclpy = pytest.importorskip("rclpy")
std_msgs = pytest.importorskip("std_msgs.msg")
from impact_detection.logger_node import BlackBoxLogger  # noqa: E402


@pytest.fixture
def logger(tmp_path):
    # another test in the same pytest run (helmet_impact's test_late_imu) may leave rclpy up
    owner = not rclpy.ok()
    if owner:
        rclpy.init()
    node = BlackBoxLogger()
    node.out_dir = tmp_path
    yield node
    node.destroy_node()
    if owner:
        rclpy.shutdown()


def _fill(node, topic, times, value=lambda i: None):
    node.buf[topic] = deque((t, value(i)) for i, t in enumerate(times))


def test_state_topic_is_not_waited_for(logger):
    Bool = std_msgs.Bool
    # gate toggled 6 times before the window end: a continuous topic this stale would lag
    _fill(logger, "/ekf/accel_gated", [1.0, 1.1, 1.2, 1.3, 1.4, 1.5], lambda i: Bool(data=i % 2 == 0))
    _fill(logger, "/imu/data_raw", [1.0, 1.1, 1.2, 1.3, 1.4, 1.5])
    assert logger._lagging(3.0) == ["/imu/data_raw"]


def test_state_topic_keeps_value_before_window(logger, monkeypatch):
    Bool = std_msgs.Bool
    _fill(logger, "/ekf/accel_gated", [0.5, 2.5], lambda i: Bool(data=[True, False][i]))
    captured = {}

    def fake_write(root, ev, streams, ctx, make_plot, max_events):
        captured.update(streams)
        return root / "x"

    monkeypatch.setattr("impact_detection.logger_node.write_crash_log", fake_write)
    ev = {"event_id": 1, "window_start": 1.0, "window_end": 3.0, "t_onset": 2.0, "hits": []}
    logger._write(ev)
    cols, rows = captured["/ekf/accel_gated"]
    times = [r[cols.index("t")] for r in rows]
    assert times == [0.5, 2.5]  # value in force at t0 (from 0.5) + the change inside the window
