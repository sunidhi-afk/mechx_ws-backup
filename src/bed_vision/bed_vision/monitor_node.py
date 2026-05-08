import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
from std_msgs.msg import String
import cv2
import numpy as np
import os

class BedMonitor(Node):
    def __init__(self):
        super().__init__('bed_monitor')
        self.subscription = self.create_subscription(Image, '/image_raw', self.listener_callback, 10)
        self.motion_pub = self.create_publisher(String, '/camera_motion', 10)
        self.bridge = CvBridge()
        self.prev_frame = None
        
        # Robust path finding for haarcascade
        common_paths = [
            '/usr/share/opencv4/haarcascades/haarcascade_frontalface_default.xml',
            '/usr/share/opencv/haarcascades/haarcascade_frontalface_default.xml'
        ]
        
        path_to_use = ""
        for p in common_paths:
            if os.path.exists(p):
                path_to_use = p
                break
        
        if not path_to_use and hasattr(cv2, 'data'):
            path_to_use = os.path.join(cv2.data.haarcascades, 'haarcascade_frontalface_default.xml')

        self.face_cascade = cv2.CascadeClassifier(path_to_use)
        if self.face_cascade.empty():
             self.get_logger().error("COULD NOT LOAD CASCADE FILE. Check if opencv-data is installed.")

    def listener_callback(self, data):
        frame = self.bridge.imgmsg_to_cv2(data, desired_encoding='bgr8')
        
        # 1. Prepare frame for motion detection (Gray and Blur)
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        gray = cv2.GaussianBlur(gray, (21, 21), 0)

        if self.prev_frame is None:
            self.prev_frame = gray
            return

        # 2. Calculate Difference between frames
        frame_delta = cv2.absdiff(self.prev_frame, gray)
        thresh = cv2.threshold(frame_delta, 25, 255, cv2.THRESH_BINARY)[1]
        thresh = cv2.dilate(thresh, None, iterations=2)

        # 3. Find "Movements" (Contours)
        contours, _ = cv2.findContours(
            thresh.copy(),
            cv2.RETR_EXTERNAL, 
            cv2.CHAIN_APPROX_SIMPLE
        )
        
        motion_detected = False
        for contour in contours:
            if cv2.contourArea(contour) < 1000: # Ignore tiny movements like dust/noise
                continue
            (x, y, w, h) = cv2.boundingRect(contour)
            cv2.rectangle(frame, (x, y), (x + w, y + h), (255, 0, 0), 2) # Blue box for motion
            motion_detected = True

        # 4. Display Logic
        status = "STABLE"
        color = (0, 255, 0)
        if motion_detected:
            status = "MOVEMENT DETECTED"
            color = (0, 165, 255) # Orange
            msg = String()
            msg.data = "MOTION DETECTED"
            self.motion_pub.publish(msg)
            self.get_logger().info("Published MOTION DETECTED")
        
        cv2.putText(frame, f"Patient Status: {status}", (10, 30), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)
        
        cv2.imshow("Völker Bed - Motion Monitor", frame)
        cv2.waitKey(1)
        
        # Update previous frame
        self.prev_frame = gray

def main(args=None):
    rclpy.init(args=args)
    rclpy.spin(BedMonitor())
    rclpy.shutdown()

if __name__ == '__main__':
    main()
