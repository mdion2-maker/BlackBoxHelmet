"""Launch the impact estimator with the sensor layout from config/."""

import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    """Start impact_estimator_node with sensor_layout.yaml loaded."""
    config = os.path.join(
        get_package_share_directory('helmet_impact'), 'config', 'sensor_layout.yaml')

    # Simulator runs publish /clock; use_sim_time keeps this node on the same clock.
    return LaunchDescription([
        DeclareLaunchArgument('use_sim_time', default_value='true'),
        Node(
            package='helmet_impact',
            executable='impact_estimator_node',
            name='impact_estimator',  # must match the top key in sensor_layout.yaml
            parameters=[config, {'use_sim_time': LaunchConfiguration('use_sim_time')}],
            output='screen',
            # helmet_sim publishes these topics for this node.
            remappings=[
                ('helmet/pressure', '/helmet/pressure'),
                ('helmet/imu', '/helmet/imu'),
            ],
        ),
    ])
