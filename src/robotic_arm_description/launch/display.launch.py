from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess
from launch.conditions import IfCondition
from launch.substitutions import AndSubstitution, LaunchConfiguration
from launch_ros.actions import Node
import xacro


def generate_launch_description():
    share = Path(get_package_share_directory("robotic_arm_description"))
    world = share / "worlds" / "workcell.sdf"
    description = xacro.process_file(str(share / "urdf" / "robotic_arm.urdf.xacro")).toxml()
    gazebo = LaunchConfiguration("gazebo")
    gui = LaunchConfiguration("gui")

    return LaunchDescription([
        DeclareLaunchArgument("gazebo", default_value="true", description="Start Gazebo Sim"),
        DeclareLaunchArgument("gui", default_value="true", description="Show the Gazebo GUI"),
        DeclareLaunchArgument("rviz", default_value="true", description="Show the arm in RViz"),
        Node(
            package="robot_state_publisher",
            executable="robot_state_publisher",
            parameters=[{"robot_description": description}],
        ),
        Node(package="joint_state_publisher", executable="joint_state_publisher"),
        ExecuteProcess(
            cmd=["gz", "sim", "-s", "-r", str(world)],
            name="gazebo_server",
            condition=IfCondition(gazebo),
            output="screen",
        ),
        ExecuteProcess(
            cmd=["gz", "sim", "-g"],
            name="gazebo_gui",
            condition=IfCondition(AndSubstitution(gazebo, gui)),
            output="screen",
        ),
        Node(
            package="ros_gz_sim",
            executable="create",
            arguments=["-world", "arm_workcell", "-topic", "/robot_description", "-name", "robotic_arm"],
            condition=IfCondition(gazebo),
            output="screen",
        ),
        Node(
            package="rviz2",
            executable="rviz2",
            arguments=["-d", str(share / "rviz" / "robotic_arm.rviz")],
            condition=IfCondition(LaunchConfiguration("rviz")),
        ),
    ])
