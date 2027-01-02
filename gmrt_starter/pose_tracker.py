import math
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist, Pose, PoseStamped, TransformStamped
from nav_msgs.msg import Path
from std_srvs.srv import Trigger
from tf2_ros import TransformBroadcaster


def normalize_angle(angle: float) -> float:
    """Wrap angle to [-pi, pi]."""
    return math.atan2(math.sin(angle), math.cos(angle))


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
        self.path_pub = self.create_publisher(Path, 'robot_path', 10)
        self.tf_broadcaster = TransformBroadcaster(self)
        self.reset_service = self.create_service(
            Trigger,
            'reset_pose',
            self.reset_pose_callback
        )

        # Robot state (meters, radians)
        self.x = 0.0
        self.y = 0.0
        self.yaw = 0.0
        self.last_time = None

        # Path trail state
        self.path_msg = Path()
        self.path_msg.header.frame_id = 'odom'
        self.last_path_x = None
        self.last_path_y = None

    def publish_state(self):
        now = self.get_clock().now().to_msg()
        qz = math.sin(self.yaw / 2.0)
        qw = math.cos(self.yaw / 2.0)

        # 1. Publish Pose topic
        pose_msg = Pose()
        pose_msg.position.x = self.x
        pose_msg.position.y = self.y
        pose_msg.orientation.z = qz
        pose_msg.orientation.w = qw
        self.publisher_.publish(pose_msg)

        # 2. Broadcast TF2 transform: odom -> base_link
        t = TransformStamped()
        t.header.stamp = now
        t.header.frame_id = 'odom'
        t.child_frame_id = 'base_link'
        t.transform.translation.x = self.x
        t.transform.translation.y = self.y
        t.transform.translation.z = 0.0
        t.transform.rotation.z = qz
        t.transform.rotation.w = qw
        self.tf_broadcaster.sendTransform(t)

        # 3. Append to /robot_path only if moved >= 2 cm (keeps RViz2 smooth)
        if (
            self.last_path_x is None
            or math.hypot(self.x - self.last_path_x, self.y - self.last_path_y) >= 0.02
        ):
            ps = PoseStamped()
            ps.header.stamp = now
            ps.header.frame_id = 'odom'
            ps.pose = pose_msg
            self.path_msg.poses.append(ps)
            self.last_path_x = self.x
            self.last_path_y = self.y

        self.path_msg.header.stamp = now
        self.path_pub.publish(self.path_msg)

    def cmd_vel_callback(self, msg: Twist):
        current_time = self.get_clock().now()
        if self.last_time is None:
            dt = 0.0
        else:
            dt = (current_time - self.last_time).nanoseconds * 1e-9
            dt = min(dt, 0.5)
        self.last_time = current_time

        self.yaw = normalize_angle(self.yaw + msg.angular.z * dt)
        self.x += msg.linear.x * math.cos(self.yaw) * dt
        self.y += msg.linear.x * math.sin(self.yaw) * dt

        self.publish_state()
        self.get_logger().info(
            f'Pose -> x: {self.x:.2f} m, y: {self.y:.2f} m, yaw: {self.yaw:.2f} rad (dt={dt:.3f}s)'
        )

    def reset_pose_callback(self, request, response):
        self.x = 0.0
        self.y = 0.0
        self.yaw = 0.0
        self.last_time = None
        self.path_msg.poses.clear()
        self.last_path_x = None
        self.last_path_y = None
        self.publish_state()
        self.get_logger().info('Pose and path reset to (0.00, 0.00, 0.00) via /reset_pose')
        response.success = True
        response.message = 'Robot pose and path successfully reset to origin.'
        return response


def main(args=None):
    rclpy.init(args=args)
    node = PoseTracker()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()