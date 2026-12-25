"""Headless (or GUI) Gazebo Harmonic sim of small_actuator_v2 with ros2_control effort interface.
ros2 launch small_actuator_v2_description sim.launch.py payload:=0.05 gui:=false
"""
import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, SetEnvironmentVariable, RegisterEventHandler
from launch.event_handlers import OnProcessExit
from launch.substitutions import Command, LaunchConfiguration, PythonExpression
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    share = get_package_share_directory("small_actuator_v2_description")
    payload = LaunchConfiguration("payload")
    gui = LaunchConfiguration("gui")
    robot_description = ParameterValue(Command([
        "xacro ", os.path.join(share, "urdf", "small_actuator_v2.urdf.xacro"), " payload:=", payload, " ", LaunchConfiguration("xacro_args")]), value_type=str)

    gz = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(get_package_share_directory("ros_gz_sim"), "launch", "gz_sim.launch.py")),
        launch_arguments={"gz_args": PythonExpression(["('' if '", gui, "' == 'true' else '-s ') + ('' if '", LaunchConfiguration("paused"), "' == 'true' else '-r ') + '-v 1 empty.sdf'"]),
                          "on_exit_shutdown": "true"}.items())

    rsp = Node(package="robot_state_publisher", executable="robot_state_publisher",
               parameters=[{"robot_description": robot_description, "use_sim_time": True}])
    spawn = Node(package="ros_gz_sim", executable="create", output="screen",
                 arguments=["-topic", "robot_description", "-name", "small_actuator_v2"])
    clock = Node(package="ros_gz_bridge", executable="parameter_bridge",
                 arguments=["/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock",
                            "/world/empty/control@ros_gz_interfaces/srv/ControlWorld"])
    ctrl = Node(package="controller_manager", executable="spawner",
                arguments=["joint_state_broadcaster", "effort_controller"])

    return LaunchDescription([
        DeclareLaunchArgument("payload", default_value="0.0", description="payload mass in kg at the gripper"),
        DeclareLaunchArgument("gui", default_value="false"),
        DeclareLaunchArgument("paused", default_value="false", description="start paused (unpause once controllers are up)"),
        DeclareLaunchArgument("xacro_args", default_value="", description="extra xacro args, e.g. wrist_effort:=10"),
        SetEnvironmentVariable("GZ_SIM_RESOURCE_PATH", os.path.dirname(share)),
        gz, rsp, clock, spawn,
        RegisterEventHandler(OnProcessExit(target_action=spawn, on_exit=[ctrl])),
    ])
