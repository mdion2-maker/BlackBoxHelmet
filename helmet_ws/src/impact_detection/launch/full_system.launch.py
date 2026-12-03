"""Everything: simulator + detection + logger + EMS (+ placeholder teammate nodes).

  ros2 launch impact_detection full_system.launch.py scenario:=motorcycle_crash seed:=2 stubs:=true
"""
from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration as LC
from launch_ros.actions import Node


def generate_launch_description():
    sim_launch = str(Path(get_package_share_directory("helmet_sim")) / "launch" / "sim.launch.py")
    det_launch = str(Path(get_package_share_directory("impact_detection")) / "launch" / "detection.launch.py")
    args = [DeclareLaunchArgument(n, default_value=v) for n, v in [
        ("scenario", "motorcycle_crash"), ("seed", "0"), ("real_time_factor", "1.0"), ("overrides", ""),
        ("record", "false"), ("bag", "helmet_bag"), ("output_dir", "~/helmet_logs"), ("stubs", "true"),
        ("exit_on_finish", "false"), ("linger_s", "30.0")]]
    sim = IncludeLaunchDescription(PythonLaunchDescriptionSource(sim_launch), launch_arguments={
        k: LC(k) for k in ("scenario", "seed", "real_time_factor", "overrides", "record", "bag",
                           "exit_on_finish", "linger_s")}.items())
    det = IncludeLaunchDescription(PythonLaunchDescriptionSource(det_launch), launch_arguments={
        "use_sim_time": "true", "output_dir": LC("output_dir")}.items())
    stubs = Node(package="team_stubs", executable="stubs_node", name="team_stubs", output="screen",
                 parameters=[{"use_sim_time": True}], condition=IfCondition(LC("stubs")))
    return LaunchDescription(args + [sim, det, stubs])
