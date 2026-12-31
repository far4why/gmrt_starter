from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        Node(
            package='gmrt_starter',
            executable='pose_tracker',
            name='pose_tracker',
            output='screen',
        ),
        Node(
            package='gmrt_starter',
            executable='go_to_goal',
            name='go_to_goal',
            output='screen',
            parameters=[{
                'goal_x': 3.0,
                'goal_y': 2.0,
                'kp_linear': 0.8,
                'kp_angular': 2.5,
                'max_linear': 1.0,
                'max_angular': 2.0,
                'goal_tolerance': 0.05,
            }],
        ),
    ])