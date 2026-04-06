from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        Node(
            package='drone_comms',
            executable='altitude_publisher',
            name='altitude_pub_node',
            output='screen',
        ),
        Node(
            package='drone_comms',
            executable='altitude_subscriber',
            name='altitude_monitor_node',
            output='screen',
        ),
    ])