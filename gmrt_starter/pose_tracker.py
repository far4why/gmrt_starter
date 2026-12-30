import math
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist, Pose
from std_srvs.srv import Trigger

class PoseTracker(Node):
    def __init__(self):
        super().__init__('pose_tracker')
        self.subscription = self.create_subscription(
            Twist,
            'cmd_vel',
            self.cmd_vel_callback,
            10
        )
        self.publisher_ = self.create_publisher(Pose, 'robot_pose', 10)
        self.reset_service = self.create_service(
            Trigger,
            'reset_pose',
            self.reset_pose_callback
        )
        # Robot's starting position (meters) and heading (radians)
        self.x = 0.0
        self.y = 0.0
        self.yaw = 0.0
        self.dt = 0.5  # Matches cmd_vel_pub's 0.5-second timer

    def cmd_vel_callback(self, msg):
        # Update heading and 2D position from incoming velocity
        self.yaw += msg.angular.z * self.dt
        self.x += msg.linear.x * math.cos(self.yaw) * self.dt
        self.y += msg.linear.x * math.sin(self.yaw) * self.dt

        # Pack into a Pose message (converting 2D yaw into a quaternion)
        pose_msg = Pose()
        pose_msg.position.x = self.x
        pose_msg.position.y = self.y
        pose_msg.orientation.z = math.sin(self.yaw / 2.0)
        pose_msg.orientation.w = math.cos(self.yaw / 2.0)

        self.publisher_.publish(pose_msg)
        self.get_logger().info(
            f'Robot Pose -> x: {self.x:.2f} m, y: {self.y:.2f} m, yaw: {self.yaw:.2f} rad'
        )
    def reset_pose_callback(self, request, response):
        self.x = 0.0
        self.y = 0.0
        self.yaw = 0.0
        self.get_logger().info('pose reset to (0.00, 0.00, 0.00) via /reset_pose service')
        response.success = True
        response.message = 'Robot pose successfully reset to origin.'
        return response

def main(args=None):
    rclpy.init(args=args)
    node = PoseTracker()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()