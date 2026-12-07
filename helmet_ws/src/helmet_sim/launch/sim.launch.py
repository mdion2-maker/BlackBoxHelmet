"""Simulator only.  ros2 launch helmet_sim sim.launch.py scenario:=motorcycle_crash seed:=3 record:=true"""
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration as LC
from launch_ros.actions import Node

RECORD_TOPICS = ["/imu/data_raw", "/imu/high_g", "/imu/mag", "/fsr/array", "/fsr/layout",
                 "/ground_truth/state", "/ground_truth/pose", "/sim/labels", "/sim/scenario", "/tf", "/tf_static"]


def generate_launch_description():
    args = [
        DeclareLaunchArgument("scenario", default_value="motorcycle_crash"),
        DeclareLaunchArgument("seed", default_value="0"),
        DeclareLaunchArgument("real_time_factor", default_value="1.0"),
        DeclareLaunchArgument("overrides", default_value=""),
        DeclareLaunchArgument("record", default_value="false"),
        DeclareLaunchArgument("bag", default_value="helmet_bag"),
        DeclareLaunchArgument("exit_on_finish", default_value="false"),
        DeclareLaunchArgument("helmet_imu_truth", default_value="true"),  # false: bridge builds it from the EKF
        DeclareLaunchArgument("helmet_pressure_topic", default_value="/helmet/pressure"),
        DeclareLaunchArgument("linger_s", default_value="30.0"),
    ]
    sim = Node(package="helmet_sim", executable="sim_node", name="helmet_sim", output="screen",
               parameters=[{"scenario": LC("scenario"), "seed": LC("seed"),
                            "real_time_factor": LC("real_time_factor"), "overrides": LC("overrides"),
                            "exit_on_finish": LC("exit_on_finish"), "linger_s": LC("linger_s"),
                            "publish_helmet_imu": LC("helmet_imu_truth"),
                            "helmet_pressure_topic": LC("helmet_pressure_topic"),
                            "use_sim_time": False}])
    rec = ExecuteProcess(cmd=["ros2", "bag", "record", "-s", "mcap", "-o", LC("bag")] + RECORD_TOPICS,
                         output="screen", condition=IfCondition(LC("record")))
    return LaunchDescription(args + [sim, rec])
