import rclpy
from rclpy.node import Node
import math
from rclpy.qos import qos_profile_sensor_data
from px4_msgs.msg import TrajectorySetpoint, OffboardControlMode, VehicleLocalPosition, VehicleCommand

class TelemetryHunter(Node):
    def __init__(self):
        super().__init__('telemetry_hunter')
        
        # Publishers (The Muscle)
        self.offboard_control_mode_publisher = self.create_publisher(OffboardControlMode, '/fmu/in/offboard_control_mode', 10)
        self.trajectory_setpoint_publisher = self.create_publisher(TrajectorySetpoint, '/fmu/in/trajectory_setpoint', 10)
        self.vehicle_command_publisher = self.create_publisher(VehicleCommand, '/fmu/in/vehicle_command', 10) # <-- SEIZES CONTROL
        
        # Subscriber (The Radar)
        self.local_pos_sub = self.create_subscription(
            VehicleLocalPosition, 
            '/fmu/out/vehicle_local_position_v1', 
            self.position_callback, 
            qos_profile_sensor_data)

        self.timer = self.create_timer(0.1, self.cmdloop_callback)
        
        self.target_x = 5.0
        self.target_y = 5.0
        self.target_z = -5.0
        
        self.current_x = 0.0
        self.current_y = 0.0
        self.current_z = 0.0
        self.target_reached = False

        self.get_logger().info("Telemetry Hunter Online. Seizing control...")

    def position_callback(self, msg):
        self.current_x = msg.x
        self.current_y = msg.y
        self.current_z = msg.z

    def cmdloop_callback(self):
        # 1. SEND HEARTBEAT (Must happen at 10Hz)
        offboard_msg = OffboardControlMode()
        offboard_msg.position = True
        offboard_msg.timestamp = int(self.get_clock().now().nanoseconds / 1000)
        self.offboard_control_mode_publisher.publish(offboard_msg)

        # 2. FORCE OFFBOARD MODE (ONLY ONCE)
        if not self.mode_switch_sent:
            command = VehicleCommand()
            command.command = VehicleCommand.VEHICLE_CMD_DO_SET_MODE
            command.param1 = 1.0 # Custom mode
            command.param2 = 6.0 # Offboard
            command.target_system = 1
            command.target_component = 1
            command.source_system = 1
            command.source_component = 1
            command.from_external = True
            command.timestamp = int(self.get_clock().now().nanoseconds / 1000)
            self.vehicle_command_publisher.publish(command)
            self.mode_switch_sent = True
            self.get_logger().info("Flight controller hijacked. Commencing strike.")

        # 3. CALCULATE DISTANCE
        distance = math.sqrt((self.target_x - self.current_x)**2 + (self.target_y - self.current_y)**2)

        if distance < 0.5 and not self.target_reached:
            self.get_logger().info(f"TARGET NEUTRALIZED. Holding hover at X:{self.current_x:.2f} Y:{self.current_y:.2f}")
            self.target_reached = True

        if not self.target_reached:
            self.get_logger().info(f"Hunting... Distance to target: {distance:.2f}m")

        # 4. SEND TRAJECTORY
        trajectory_msg = TrajectorySetpoint()
        trajectory_msg.position = [self.target_x, self.target_y, self.target_z]
        trajectory_msg.velocity = [float('nan'), float('nan'), float('nan')]
        trajectory_msg.acceleration = [float('nan'), float('nan'), float('nan')]
        trajectory_msg.jerk = [float('nan'), float('nan'), float('nan')]
        trajectory_msg.yaw = 0.785
        trajectory_msg.timestamp = int(self.get_clock().now().nanoseconds / 1000)
        self.trajectory_setpoint_publisher.publish(trajectory_msg)

def main(args=None):
    rclpy.init(args=args)
    hunter = TelemetryHunter()
    rclpy.spin(hunter)
    hunter.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
