import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy, HistoryPolicy, DurabilityPolicy
from px4_msgs.msg import OffboardControlMode, TrajectorySetpoint, VehicleCommand

class MasterTakeoff(Node):
    def __init__(self):
        super().__init__('master_takeoff')

        qos = QoSProfile(reliability=ReliabilityPolicy.BEST_EFFORT, durability=DurabilityPolicy.TRANSIENT_LOCAL, history=HistoryPolicy.KEEP_LAST, depth=1)

        # Correct namespaces: direct to /fmu/in/
        self.offboard_pub = self.create_publisher(OffboardControlMode, '/fmu/in/offboard_control_mode', qos)
        self.setpoint_pub = self.create_publisher(TrajectorySetpoint, '/fmu/in/trajectory_setpoint', qos)
        self.command_pub = self.create_publisher(VehicleCommand, '/fmu/in/vehicle_command', qos)

        self.timer = self.create_timer(0.1, self.timer_callback)
        self.iteration = 0

    def timer_callback(self):
        # 1. ALWAYS send heartbeat setpoints (Required for Offboard mode)
        offboard_msg = OffboardControlMode()
        offboard_msg.position = True
        offboard_msg.velocity = False
        offboard_msg.acceleration = False
        offboard_msg.timestamp = int(self.get_clock().now().nanoseconds / 1000)
        self.offboard_pub.publish(offboard_msg)

        setpoint_msg = TrajectorySetpoint()
        setpoint_msg.position = [0.0, 0.0, -5.0] # 5 meters UP (Z is negative)
        setpoint_msg.timestamp = int(self.get_clock().now().nanoseconds / 1000)
        self.setpoint_pub.publish(setpoint_msg)

        # 2. Sequence
        if self.iteration == 20: # Wait 2 seconds for heartbeats to register
            self.get_logger().info("Switching to OFFBOARD mode...")
            self.publish_vehicle_command(VehicleCommand.VEHICLE_CMD_DO_SET_MODE, 1.0, 6.0)

        if self.iteration == 30: # Wait 1 second after mode switch
            self.get_logger().info("ARMING...")
            self.publish_vehicle_command(VehicleCommand.VEHICLE_CMD_COMPONENT_ARM_DISARM, 1.0, 21196.0)

        if self.iteration == 40:
            self.get_logger().info("TAKEOFF COMMANDED. Drone should climb to 5m.")

        self.iteration += 1

    def publish_vehicle_command(self, command, p1=0.0, p2=0.0):
        msg = VehicleCommand()
        msg.command, msg.param1, msg.param2 = command, p1, p2
        msg.target_system, msg.target_component = 1, 1
        msg.source_system, msg.source_component = 1, 1
        msg.from_external = True
        msg.timestamp = int(self.get_clock().now().nanoseconds / 1000)
        self.command_pub.publish(msg)

def main():
    rclpy.init()
    rclpy.spin(MasterTakeoff())
    rclpy.shutdown()

if __name__ == '__main__':
    main()
