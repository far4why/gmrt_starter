import math
import rclpy
from rclpy.node import Node
from rclpy.parameter import Parameter
from geometry_msgs.msg import Twist, Pose, PoseStamped
from std_msgs.msg import Bool


def normalize_angle(angle: float) -> float:
    """Wrap angle to [-pi, pi]."""
    return math.atan2(math.sin(angle), math.cos(angle))


def clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


class GoToGoalController(Node):
    def __init__(self):
        super().__init__('go_to_goal')

        # Tunable ROS 2 parameters
        self.declare_parameter('goal_x', 3.0)
        self.declare_parameter('goal_y', 2.0)
        self.declare_parameter('kp_linear', 0.8)
        self.declare_parameter('kp_angular', 2.5)
        self.declare_parameter('max_linear', 1.0)
        self.declare_parameter('max_angular', 2.0)
        self.declare_parameter('goal_tolerance', 0.05)

        self.cmd_pub = self.create_publisher(Twist, 'cmd_vel', 10)
        self.pose_sub = self.create_subscription(
            Pose,
            'robot_pose',
            self.pose_callback,
            10
        )
        # Listen to RViz2's "2D Goal Pose" tool
        self.goal_sub = self.create_subscription(
            PoseStamped,
            'goal_pose',
            self.goal_pose_callback,
            10
        )
        # Listen to hardware IR E-Stop from serial_bridge
        self.obstacle_sub = self.create_subscription(
            Bool,
            'obstacle_detected',
            self.obstacle_callback,
            10
        )

        self.x = 0.0
        self.y = 0.0
        self.yaw = 0.0
        self.goal_reached = False
        self.obstacle_detected = False

        # Fixed 20 Hz control loop (dt = 0.05 s)
        self.timer = self.create_timer(0.05, self.control_loop)
        self.get_logger().info(
            'GoToGoal controller started (20 Hz). Listening on /goal_pose and /obstacle_detected.'
        )

    def pose_callback(self, msg: Pose):
        self.x = msg.position.x
        self.y = msg.position.y
        self.yaw = normalize_angle(
            2.0 * math.atan2(msg.orientation.z, msg.orientation.w)
        )

    def goal_pose_callback(self, msg: PoseStamped):
        new_x = float(msg.pose.position.x)
        new_y = float(msg.pose.position.y)
        self.set_parameters([
            Parameter('goal_x', Parameter.Type.DOUBLE, new_x),
            Parameter('goal_y', Parameter.Type.DOUBLE, new_y),
        ])
        self.goal_reached = False
        self.get_logger().info(f'New RViz2 goal received: ({new_x:.2f}, {new_y:.2f})')

    def obstacle_callback(self, msg: Bool):
        if msg.data != self.obstacle_detected:
            self.obstacle_detected = msg.data
            if self.obstacle_detected:
                self.get_logger().warn('E-Stop triggered by IR sensor! Halting robot.')
            else:
                self.get_logger().info('Obstacle cleared. Resuming navigation.')

    def control_loop(self):
        cmd = Twist()

        # Priority 1: Hardware E-Stop override
        if self.obstacle_detected:
            self.cmd_pub.publish(cmd)
            return

        goal_x = self.get_parameter('goal_x').value
        goal_y = self.get_parameter('goal_y').value
        kp_v = self.get_parameter('kp_linear').value
        kp_w = self.get_parameter('kp_angular').value
        v_max = self.get_parameter('max_linear').value
        w_max = self.get_parameter('max_angular').value
        tol = self.get_parameter('goal_tolerance').value

        dx = goal_x - self.x
        dy = goal_y - self.y
        distance = math.hypot(dx, dy)

        if distance < tol:
            self.cmd_pub.publish(cmd)
            if not self.goal_reached:
                self.get_logger().info(
                    f'Goal reached! ({self.x:.2f}, {self.y:.2f}) within {tol:.2f} m'
                )
                self.goal_reached = True
            return

        self.goal_reached = False
        desired_yaw = math.atan2(dy, dx)
        heading_error = normalize_angle(desired_yaw - self.yaw)

        angular_cmd = clamp(kp_w * heading_error, -w_max, w_max)
        alignment = max(0.0, math.cos(heading_error))
        linear_cmd = clamp(kp_v * distance * alignment, 0.0, v_max)

        cmd.linear.x = linear_cmd
        cmd.angular.z = angular_cmd
        self.cmd_pub.publish(cmd)


def main(args=None):
    rclpy.init(args=args)
    node = GoToGoalController()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
