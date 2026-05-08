import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from sensor_msgs.msg import Image

class VisionBridge(Node):
    def __init__(self):
        super().__init__('vision_bridge')
        # Subscribes to the camera node
        self.subscription = self.create_subscription(Image, '/image_raw', self.dummy_callback, 10)
        # Publisher to talk to the Pi
        self.publisher_ = self.create_publisher(String, 'bed_commands', 10)
        
        # Timer to send a test command every 5 seconds so we can see if it works
        self.timer = self.create_timer(5.0, self.send_test_command)

    def dummy_callback(self, msg):
        pass # This just keeps the connection to the camera alive

    def send_test_command(self):
        msg = String()
        msg.data = 'MOVE_BED'
        self.publisher_.publish(msg)
        self.get_logger().info('Sent: MOVE_BED to the network')

def main(args=None):
    rclpy.init(args=args)
    node = VisionBridge()
    rclpy.spin(node)
    rclpy.shutdown()

if __name__ == '__main__':
    main()