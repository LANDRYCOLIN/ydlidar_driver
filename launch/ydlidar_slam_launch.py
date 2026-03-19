#!/usr/bin/python3

from ament_index_python.packages import get_package_share_directory

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import LifecycleNode, Node

import os


def generate_launch_description():
    ydlidar_share_dir = get_package_share_directory('ydlidar_ros2_driver')
    slam_share_dir = get_package_share_directory('slam_toolbox')

    lidar_params_file = LaunchConfiguration('lidar_params_file')
    slam_params_file = LaunchConfiguration('slam_params_file')
    use_sim_time = LaunchConfiguration('use_sim_time')
    start_rviz = LaunchConfiguration('start_rviz')
    rviz_config_file = LaunchConfiguration('rviz_config_file')

    lidar_params_declare = DeclareLaunchArgument(
        'lidar_params_file',
        default_value=os.path.join(ydlidar_share_dir, 'params', 'X2.yaml'),
        description='Path to the YDLIDAR ROS2 parameters file.',
    )
    slam_params_declare = DeclareLaunchArgument(
        'slam_params_file',
        default_value=os.path.join(ydlidar_share_dir, 'params', 'slam_ydlidar.yaml'),
        description='Path to the slam_toolbox parameters file.',
    )
    use_sim_time_declare = DeclareLaunchArgument(
        'use_sim_time',
        default_value='false',
        description='Use simulation (Gazebo) clock if true.',
    )
    start_rviz_declare = DeclareLaunchArgument(
        'start_rviz',
        default_value='true',
        description='Start RViz2 if true.',
    )
    rviz_config_declare = DeclareLaunchArgument(
        'rviz_config_file',
        default_value=os.path.join(ydlidar_share_dir, 'config', 'ydlidar.rviz'),
        description='Path to the RViz2 config file.',
    )

    driver_node = LifecycleNode(
        package='ydlidar_ros2_driver',
        executable='ydlidar_ros2_driver_node',
        name='ydlidar_ros2_driver_node',
        namespace='/',
        output='screen',
        emulate_tty=True,
        parameters=[lidar_params_file],
    )

    tf2_node = Node(
        package='tf2_ros',
        executable='static_transform_publisher',
        name='static_tf_pub_laser',
        arguments=[
            '--x', '0.0',
            '--y', '0.0',
            '--z', '0.02',
            '--roll', '0.0',
            '--pitch', '0.0',
            '--yaw', '0.0',
            '--frame-id', 'base_link',
            '--child-frame-id', 'laser_frame',
        ],
    )

    slam_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(slam_share_dir, 'launch', 'online_async_launch.py')
        ),
        launch_arguments={
            'slam_params_file': slam_params_file,
            'use_sim_time': use_sim_time,
        }.items(),
    )

    rviz2_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        arguments=['-d', rviz_config_file],
        condition=IfCondition(start_rviz),
    )

    return LaunchDescription([
        lidar_params_declare,
        slam_params_declare,
        use_sim_time_declare,
        start_rviz_declare,
        rviz_config_declare,
        driver_node,
        tf2_node,
        slam_launch,
        rviz2_node,
    ])
