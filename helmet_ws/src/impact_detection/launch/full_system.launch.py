"""Everything: simulator + detection + logger + EMS + the teammates' nodes that are built
(Maggie's helmet_impact, Mack's helmet_ekf), with team_stubs filling in whatever is missing.

  ros2 launch impact_detection full_system.launch.py scenario:=motorcycle_crash seed:=2
  ros2 launch impact_detection full_system.launch.py ekf:=false maggie:=false   # stubs only

ekf:=true   Mack's EKF publishes /ekf/*; the EKF stub is off; helmet_imu_bridge builds
            /helmet/imu from the IMU + EKF orientation instead of simulator ground truth.
maggie:=true Maggie's estimator; the localization stub is off.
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


def _have(pkg):
    try:
        get_package_share_directory(pkg)
        return True
    except Exception:
        return False


def generate_launch_description():
    have_ekf, have_maggie = _have("helmet_ekf"), _have("helmet_impact")
    sim_launch = str(Path(get_package_share_directory("helmet_sim")) / "launch" / "sim.launch.py")
    det_launch = str(Path(get_package_share_directory("impact_detection")) / "launch" / "detection.launch.py")
    args = [DeclareLaunchArgument(n, default_value=v) for n, v in [
        ("scenario", "motorcycle_crash"), ("seed", "0"), ("real_time_factor", "1.0"), ("overrides", ""),
        ("record", "false"), ("bag", "helmet_bag"), ("output_dir", "~/helmet_logs"), ("stubs", "true"),
        ("exit_on_finish", "false"), ("linger_s", "30.0"),
        ("maggie", "true" if have_maggie else "false"), ("ekf", "true" if have_ekf else "false")]]
    not_ekf = PythonExpression(["'", LC("ekf"), "'.lower() != 'true'"])
    sim = IncludeLaunchDescription(PythonLaunchDescriptionSource(sim_launch), launch_arguments={
        **{k: LC(k) for k in ("scenario", "seed", "real_time_factor", "overrides", "record", "bag",
                              "exit_on_finish", "linger_s")}, "helmet_imu_truth": not_ekf,
        # with the bridge, it forwards pressure right after the matching IMU sample
        "helmet_pressure_topic": PythonExpression(["'/sim/helmet_pressure' if '", LC("ekf"),
                                                   "'.lower() == 'true' else '/helmet/pressure'"])}.items())
    det = IncludeLaunchDescription(PythonLaunchDescriptionSource(det_launch), launch_arguments={
        "use_sim_time": "true", "output_dir": LC("output_dir")}.items())
    # With Maggie's estimator running, the localization stub must not also publish
    # /impact/location and /impact/force.
    stub_loc = ParameterValue(PythonExpression(["'", LC("maggie"), "'.lower() != 'true'"]), value_type=bool)
    stubs = Node(package="team_stubs", executable="stubs_node", name="team_stubs", output="screen",
                 parameters=[{"use_sim_time": True, "enable_localization": stub_loc,
                              "enable_ekf": ParameterValue(not_ekf, value_type=bool)}],
                 condition=IfCondition(LC("stubs")))
    actions = args + [sim, det, stubs]
    try:  # Maggie's pressure-array impact estimator (helmet_impact), optional
        maggie_launch = str(Path(get_package_share_directory("helmet_impact")) / "launch" / "impact_estimator.launch.py")
        actions.append(IncludeLaunchDescription(PythonLaunchDescriptionSource(maggie_launch),
                                                condition=IfCondition(LC("maggie"))))
    except Exception:
        pass
    if have_ekf:  # Mack's EKF + the bridge that feeds its orientation to Maggie's /helmet/imu
        ekf_launch = str(Path(get_package_share_directory("helmet_ekf")) / "launch" / "ekf.launch.py")
        actions.append(IncludeLaunchDescription(PythonLaunchDescriptionSource(ekf_launch),
                                                launch_arguments={"use_sim_time": "true"}.items(),
                                                condition=IfCondition(LC("ekf"))))
        actions.append(Node(package="impact_detection", executable="imu_bridge_node",
                            name="helmet_imu_bridge", output="screen", parameters=[{"use_sim_time": True}],
                            condition=IfCondition(LC("ekf"))))
    return LaunchDescription(actions)
