"""Live demo: full system + RViz view of the helmet (status colour, FSR pressure, impact
arrows, EMS countdown). Runs at half speed by default so the crash is easy to follow.

  ros2 launch impact_detection demo.launch.py                       # motorcycle crash
  ros2 launch impact_detection demo.launch.py scenario:=helmet_drop  # rejected false impact
  ros2 service call /alert/cancel std_srvs/srv/Trigger              # "I'm OK" during the countdown
"""
from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, LogInfo
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration as LC
from launch_ros.actions import Node


def generate_launch_description():
    share = Path(get_package_share_directory("impact_detection"))
    args = [DeclareLaunchArgument(n, default_value=v) for n, v in [
        ("scenario", "motorcycle_crash"), ("seed", "0"), ("real_time_factor", "0.5"),
        ("output_dir", "~/helmet_logs"), ("stubs", "true"), ("maggie", "true"), ("ekf", "true"),
        ("motion", "true"), ("linger_s", "60.0")]]
    full = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(str(share / "launch" / "full_system.launch.py")),
        launch_arguments={k: LC(k) for k in ("scenario", "seed", "real_time_factor", "output_dir",
                                             "stubs", "maggie", "ekf", "motion", "linger_s")}.items())
    viz = Node(package="impact_detection", executable="viz_node", name="demo_viz", output="screen",
               parameters=[{"use_sim_time": True}])
    rviz = Node(package="rviz2", executable="rviz2", name="rviz2", output="log",
                arguments=["-d", str(share / "config" / "demo.rviz")], parameters=[{"use_sim_time": True}])
    hint = LogInfo(msg="DEMO: during the EMS countdown, cancel with:  "
                       "ros2 service call /alert/cancel std_srvs/srv/Trigger")
    return LaunchDescription(args + [hint, full, viz, rviz])
