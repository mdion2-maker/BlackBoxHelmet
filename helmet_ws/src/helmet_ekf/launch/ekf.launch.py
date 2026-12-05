"""Helmet EKF node (reads config/ekf.yaml).

  ros2 launch helmet_ekf ekf.launch.py                          with the simulator (sim time)
  ros2 launch helmet_ekf ekf.launch.py sim_calibration:=false   use accel_bias/gyro_bias from the yaml

To run inside the full system, team_stubs must NOT also publish /ekf/*: see README.md.
"""
from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration as LC
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    cfg = str(Path(get_package_share_directory("helmet_ekf")) / "config" / "ekf.yaml")
    args = [
        DeclareLaunchArgument("use_sim_time", default_value="true"),
        DeclareLaunchArgument("sim_calibration", default_value="true"),
    ]
    node = Node(
        package="helmet_ekf", executable="ekf_node", name="helmet_ekf", output="screen",
        parameters=[cfg, {
            "use_sim_time": ParameterValue(LC("use_sim_time"), value_type=bool),
            "sim_calibration": ParameterValue(LC("sim_calibration"), value_type=bool),
        }],
    )
    return LaunchDescription(args + [node])
