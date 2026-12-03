"""Detector + black-box logger + EMS stub (run against the sim, a bag, or real hardware).

  ros2 launch impact_detection detection.launch.py use_sim_time:=true output_dir:=~/helmet_logs
"""
from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration as LC
from launch_ros.actions import Node


def generate_launch_description():
    cfg = str(Path(get_package_share_directory("impact_detection")) / "config" / "detector.yaml")
    args = [DeclareLaunchArgument("use_sim_time", default_value="true"),
            DeclareLaunchArgument("output_dir", default_value="~/helmet_logs"),
            DeclareLaunchArgument("params", default_value=cfg)]
    common = {"use_sim_time": LC("use_sim_time")}
    out = {"output_dir": LC("output_dir")}
    return LaunchDescription(args + [
        Node(package="impact_detection", executable="detector_node", name="impact_detector",
             output="screen", parameters=[LC("params"), common]),
        Node(package="impact_detection", executable="logger_node", name="black_box_logger",
             output="screen", parameters=[LC("params"), common, out]),
        Node(package="impact_detection", executable="ems_node", name="ems_alert",
             output="screen", parameters=[LC("params"), common, out]),
    ])
