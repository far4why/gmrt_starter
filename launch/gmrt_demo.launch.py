from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        Node(
            package='gmrt_starter',
            executable='cmd_vel_pub',
            name='cmd_vel_pub',
            output='screen',
            parameters=[{
                'linear_speed': 1.0,
                'angular_speed': 0.5,
            }]
        ),
        Node(
            package='gmrt_starter',
            executable='pose_tracker',
            name='pose_tracker',
            output='screen',
        ),
    ])