"""Everything: simulator + detection + logger + EMS (+ placeholder teammate nodes, + Maggie's
helmet_impact estimator if that package is built).

  ros2 launch impact_detection full_system.launch.py scenario:=motorcycle_crash seed:=2 stubs:=true maggie:=true
"""
from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration as LC, PythonExpression
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    sim_launch = str(Path(get_package_share_directory("helmet_sim")) / "launch" / "sim.launch.py")
    det_launch = str(Path(get_package_share_directory("impact_detection")) / "launch" / "detection.launch.py")
    args = [DeclareLaunchArgument(n, default_value=v) for n, v in [
        ("scenario", "motorcycle_crash"), ("seed", "0"), ("real_time_factor", "1.0"), ("overrides", ""),
        ("record", "false"), ("bag", "helmet_bag"), ("output_dir", "~/helmet_logs"), ("stubs", "true"),
        ("exit_on_finish", "false"), ("linger_s", "30.0"), ("maggie", "true")]]
    sim = IncludeLaunchDescription(PythonLaunchDescriptionSource(sim_launch), launch_arguments={
        k: LC(k) for k in ("scenario", "seed", "real_time_factor", "overrides", "record", "bag",
                           "exit_on_finish", "linger_s")}.items())
    det = IncludeLaunchDescription(PythonLaunchDescriptionSource(det_launch), launch_arguments={
        "use_sim_time": "true", "output_dir": LC("output_dir")}.items())
    # With Maggie's estimator running, the localization stub must not also publish
    # /impact/location and /impact/force.
    stub_loc = ParameterValue(PythonExpression(["'", LC("maggie"), "'.lower() != 'true'"]), value_type=bool)
    stubs = Node(package="team_stubs", executable="stubs_node", name="team_stubs", output="screen",
                 parameters=[{"use_sim_time": True, "enable_localization": stub_loc}],
                 condition=IfCondition(LC("stubs")))
    actions = args + [sim, det, stubs]
    try:  # Maggie's pressure-array impact estimator (helmet_impact), optional
        maggie_launch = str(Path(get_package_share_directory("helmet_impact")) / "launch" / "impact_estimator.launch.py")
        actions.append(IncludeLaunchDescription(PythonLaunchDescriptionSource(maggie_launch),
                                                condition=IfCondition(LC("maggie"))))
    except Exception:
        pass
    return LaunchDescription(actions)
