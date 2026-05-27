import rclpy
from rclpy.node import Node
from px4_msgs.msg import VehicleCommand
import time

class SwarmMaster(Node):
    def __init__(self):
        super().__init__('swarm_master')
        self.declare_parameter('drone_count', 2)
        self.drone_count = self.get_parameter('drone_count').value
        
        # We will send commands in a sequence
        self.timer = self.create_timer(2.0, self.master_callback)
        self.step = 0

    def send_cmd(self, drone_id, command, p1=0.0, p2=0.0, p7=0.0):
        msg = VehicleCommand()
        msg.command = command
        msg.param1 = p1
        msg.param2 = p2
        msg.param7 = p7
        msg.target_system = drone_id
        msg.target_component = 1
        msg.source_system = 1
        msg.source_component = 1
        msg.from_external = True
        msg.timestamp = int(self.get_clock().now().nanoseconds / 1000)
        
        pub = self.create_publisher(VehicleCommand, f'/px4_{drone_id}/fmu/in/vehicle_command', 10)
        pub.publish(msg)
        self.get_logger().info(f'Drone {drone_id}: Sent Cmd {command}')

    def master_callback(self):
        if self.step == 0:
            for i in range(1, self.drone_count + 1):
                # 400 = ARM, 1.0 = Arm, 21196 = Force
                self.send_cmd(i, 400, 1.0, 21196.0)
            self.get_logger().info("--- Arming Sent ---")
        
        elif self.step == 1:
            for i in range(1, self.drone_count + 1):
                # 22 = Takeoff, p7 = Altitude
                self.send_cmd(i, 22, p7=5.0)
            self.get_logger().info("--- Takeoff Sent ---")
            self.timer.cancel() # Stop after takeoff
            
        self.step += 1

def main():
    rclpy.init()
    rclpy.spin(SwarmMaster())
    rclpy.shutdown()

if __name__ == '__main__':
    main()
