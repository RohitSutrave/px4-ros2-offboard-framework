from launch import LaunchDescription
from launch.actions import ExecuteProcess


def generate_launch_description():

    xrce_agent = ExecuteProcess(
        cmd=[
            'MicroXRCEAgent',
            'udp4',
            '-p',
            '8888'
        ],
        output='screen'
    )

    px4_sitl = ExecuteProcess(
        cmd=[
            'bash',
            '-c',
            'cd ~/PX4-Autopilot && make px4_sitl gz_x500'
        ],
        output='screen'
    )

    mission_node = ExecuteProcess(
        cmd=[
            'bash',
            '-c',
            'source /opt/ros/humble/setup.bash && '
            'source ~/px4_ws/install/setup.bash && '
            'python3 ~/github/px4-ros2-offboard-framework/scripts/mission.py'
        ],
        shell=True,
        output='screen'
    )

    return LaunchDescription([
        xrce_agent,
        px4_sitl,
        mission_node
    ])
