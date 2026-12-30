import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist


class CmdVelPublisher(Node):
    def __init__(self):
        super().__init__('cmd_vel_pub')
        # Declare parameters with default values
        self.declare_parameter('linear_speed', 0.5)
        self.declare_parameter('angular_speed', 0.2)

        self.publisher_ = self.create_publisher(Twist, 'cmd_vel', 10)
        self.timer = self.create_timer(0.5, self.timer_callback)

    def timer_callback(self):
        msg = Twist()
        # Read the current parameter values every tick
        msg.linear.x = self.get_parameter('linear_speed').value
        msg.angular.z = self.get_parameter('angular_speed').value

        self.publisher_.publish(msg)
        self.get_logger().info(
            f'Publishing cmd_vel -> linear.x: {msg.linear.x:.2f}, angular.z: {msg.angular.z:.2f}'
        )


def main(args=None):
    rclpy.init(args=args)
    node = CmdVelPublisher()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()