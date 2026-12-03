"""Launch the impact estimator with the sensor layout from config/."""

import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    """Start impact_estimator_node with sensor_layout.yaml loaded."""
    config = os.path.join(
        get_package_share_directory('helmet_impact'), 'config', 'sensor_layout.yaml')

    return LaunchDescription([
        Node(
            package='helmet_impact',
            executable='impact_estimator_node',
            name='impact_estimator',  # must match the top key in sensor_layout.yaml
            parameters=[config],
            output='screen',
            # Change these if the MATLAB simulation publishes on other topics.
            remappings=[
                ('helmet/pressure', '/helmet/pressure'),
                ('helmet/imu', '/helmet/imu'),
            ],
        ),
    ])
