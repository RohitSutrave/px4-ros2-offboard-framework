import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import cv2
import numpy as np
from rclpy.qos import qos_profile_sensor_data

class TargetTracker(Node):
    def __init__(self):
        super().__init__('target_tracker')
        
        # Subscribe using the SENSOR DATA QoS profile (Crucial for video feeds)
        self.subscription = self.create_subscription(
            Image, 
            '/world/default/model/x500_vision_0/link/base_link/sensor/camera_front/image', 
            self.image_callback, 
            qos_profile_sensor_data)
        
        self.bridge = CvBridge()
        self.get_logger().info("Vision Node Started. Waiting for video feed...")

    def image_callback(self, msg):
        try:
            # 1. Convert ROS 2 Image to OpenCV format
            cv_image = self.bridge.imgmsg_to_cv2(msg, "bgr8")
            
            # 2. Convert BGR to HSV
            hsv = cv2.cvtColor(cv_image, cv2.COLOR_BGR2HSV)
            
            # 3. Define the color RED in HSV space
            lower_red = np.array([0, 120, 70])
            upper_red = np.array([10, 255, 255])
            mask1 = cv2.inRange(hsv, lower_red, upper_red)
            
            lower_red_high = np.array([170, 120, 70])
            upper_red_high = np.array([180, 255, 255])
            mask2 = cv2.inRange(hsv, lower_red_high, upper_red_high)
            
            mask = mask1 + mask2
            
            # 4. Find the center of the red blob
            M = cv2.moments(mask)
            if M["m00"] > 500:
                cx = int(M["m10"] / M["m00"])
                cy = int(M["m01"] / M["m00"])
                
                # Draw a green circle on the target
                cv2.circle(cv_image, (cx, cy), 20, (0, 255, 0), 3)
                
                # Calculate X-axis error
                error_x = cx - (cv_image.shape[1] // 2)
                
                self.get_logger().info(f"TARGET ACQUIRED | X-Error: {error_x} pixels")
            else:
                self.get_logger().info("Scanning for target...")

            # 5. Show the live feed
            cv2.imshow("Drone Eyes", cv_image)
            cv2.imshow("Red Mask", mask)
            cv2.waitKey(1)
            
        except Exception as e:
            self.get_logger().error(f"Failed to process image: {e}")

def main():
    rclpy.init()
    node = TargetTracker()
    rclpy.spin(node)
    cv2.destroyAllWindows()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
