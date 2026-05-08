from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        # 1. Start the Camera Driver
        Node(
            package='usb_cam',
            executable='usb_cam_node_exe',
            name='camera_node',
            parameters=[
                {'video_device': '/dev/video2'},
                {'pixel_format': 'mjpeg2rgb'},
                {'image_width': 640},
                {'image_height': 480}
            ]
        ),
        # 2. Start your Motion Monitor
        Node(
            package='bed_vision',
            executable='monitor',
            name='motion_monitor_node',
            output='screen'
        )
    ])
