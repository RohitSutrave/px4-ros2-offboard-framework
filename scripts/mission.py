import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from px4_msgs.msg import OffboardControlMode, TrajectorySetpoint, VehicleCommand, VehicleLocalPosition, VehicleStatus
import math
import sys

class MissionController(Node):
    def __init__(self):
        super().__init__('mission_controller')

        # Publishers
        self.offboard_pub = self.create_publisher(OffboardControlMode, '/fmu/in/offboard_control_mode', 10)
        self.setpoint_pub = self.create_publisher(TrajectorySetpoint, '/fmu/in/trajectory_setpoint', 10)
        self.command_pub = self.create_publisher(VehicleCommand, '/fmu/in/vehicle_command', 10)

        # Subscribers (FIXED: Listening to v2)
        self.position_sub = self.create_subscription(VehicleLocalPosition, '/fmu/out/vehicle_local_position_v1', self.position_callback, qos_profile_sensor_data)
        self.status_sub = self.create_subscription(VehicleStatus, '/fmu/out/vehicle_status_v2', self.status_callback, qos_profile_sensor_data)

        # Timer (10 Hz)
        self.timer = self.create_timer(0.1, self.timer_callback)

        # State Variables
        self.state = "STREAMING_HEARTBEATS"
        self.heartbeat_counter = 0
        self.x = 0.0
        self.y = 0.0
        self.z = 0.0
        self.armed = False
        self.nav_state = 0

        # Mission Variables
        self.target_position = [0.0, 0.0, -5.0]
        self.target_yaw = 0.0
        self.rotation_accumulated = 0.0
        self.hover_start_time = 0.0

        self.get_logger().info("Mission Controller Started. Spooling up safety heartbeats...")

    def position_callback(self, msg):
        self.x = msg.x
        self.y = msg.y
        self.z = msg.z

    def status_callback(self, msg):
        self.armed = msg.arming_state == 2
        self.nav_state = msg.nav_state

    def distance_to_target(self):
        return math.sqrt((self.x - self.target_position[0]) ** 2 + (self.y - self.target_position[1]) ** 2 + (self.z - self.target_position[2]) ** 2)

    def publish_vehicle_command(self, command, p1=0.0, p2=0.0, p3=0.0):
        msg = VehicleCommand()
        msg.command = command
        msg.param1 = float(p1)
        msg.param2 = float(p2)
        msg.param3 = float(p3)
        msg.target_system = 1
        msg.target_component = 1
        msg.source_system = 1
        msg.source_component = 1
        msg.from_external = True
        msg.timestamp = int(self.get_clock().now().nanoseconds / 1000)
        self.command_pub.publish(msg)

    def timer_callback(self):
        # 1. ALWAYS SEND HEARTBEAT
        offboard_msg = OffboardControlMode()
        offboard_msg.position = True
        offboard_msg.timestamp = int(self.get_clock().now().nanoseconds / 1000)
        self.offboard_pub.publish(offboard_msg)

        # 2. ALWAYS SEND SETPOINT (FIXED: Unchained velocity limits)
        setpoint_msg = TrajectorySetpoint()
        setpoint_msg.position = self.target_position
        setpoint_msg.yaw = self.target_yaw
        setpoint_msg.velocity = [float('nan'), float('nan'), float('nan')]
        setpoint_msg.acceleration = [float('nan'), float('nan'), float('nan')]
        setpoint_msg.jerk = [float('nan'), float('nan'), float('nan')]
        setpoint_msg.timestamp = int(self.get_clock().now().nanoseconds / 1000)
        self.setpoint_pub.publish(setpoint_msg)

        # -----------------------
        # STATE MACHINE LOGIC
        # -----------------------

        if self.state == "STREAMING_HEARTBEATS":
            self.heartbeat_counter += 1
            if self.heartbeat_counter >= 15: # Wait 1.5 seconds to satisfy PX4 safety checks
                self.state = "ARMING"
                self.get_logger().info("Heartbeats accepted. Arming Drone...")
                self.publish_vehicle_command(VehicleCommand.VEHICLE_CMD_COMPONENT_ARM_DISARM, 1.0)

        elif self.state == "ARMING":
            if self.armed:
                self.state = "OFFBOARD"
                self.get_logger().info("Armed. Switching to OFFBOARD control...")
                self.publish_vehicle_command(VehicleCommand.VEHICLE_CMD_DO_SET_MODE, 1.0, 6.0)

        elif self.state == "OFFBOARD":
            if self.nav_state == 14: # 14 = Offboard Mode
                self.state = "TAKEOFF"
                self.get_logger().info("OFFBOARD Confirmed. Commencing Takeoff to (0, 0, -5).")

        elif self.state == "TAKEOFF":
            if self.distance_to_target() < 0.3:
                self.state = "GOTO1"
                self.target_position = [5.0, 5.0, -5.0]
                self.get_logger().info("Altitude reached. Pushing forward to (5, 5, -5).")

        elif self.state == "GOTO1":
            if self.distance_to_target() < 0.3:
                self.state = "ROTATE"
                self.get_logger().info("Waypoint 1 reached. Commencing 2 full rotations.")

        elif self.state == "ROTATE":
            self.target_yaw += 0.1 # Rotate 1 radian per second
            self.rotation_accumulated += 0.1
            if self.rotation_accumulated >= (4 * math.pi): # 2 full turns
                self.state = "HOVER"
                self.hover_start_time = self.get_clock().now().nanoseconds / 1e9
                self.get_logger().info("Rotation complete. Holding hover for 10 seconds.")

        elif self.state == "HOVER":
            current_time = self.get_clock().now().nanoseconds / 1e9
            if (current_time - self.hover_start_time) > 10.0:
                self.state = "GOTO2"
                self.target_position = [8.0, 7.0, -10.0]
                self.get_logger().info("Hover complete. Pushing to final coordinate (8, 7, -10).")

        elif self.state == "GOTO2":
            if self.distance_to_target() < 0.5:
                self.state = "RTL"
                self.get_logger().info("Final waypoint reached. Triggering Return To Launch (RTL).")
                # Trigger Auto RTL (Base Mode 1, Main Mode 4, Sub Mode 5)
                self.publish_vehicle_command(VehicleCommand.VEHICLE_CMD_DO_SET_MODE, 1.0, 4.0, 5.0)

        elif self.state == "RTL":
            if self.nav_state == 5: # 5 = Auto RTL Mode
                self.get_logger().info("RTL Confirmed. Mission Complete.")
                sys.exit(0)

def main():
    rclpy.init()
    node = MissionController()
    try:
        rclpy.spin(node)
    except SystemExit:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
