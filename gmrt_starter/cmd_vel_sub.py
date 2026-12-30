import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist


class CmdVelSubscriber(Node):
    def __init__(self):
        super().__init__('cmd_vel_sub')
        self.subscription = self.create_subscription(
            Twist,
            'cmd_vel',
            self.listener_callback,
            10
        )

    def listener_callback(self, msg):
        self.get_logger().info(
            f'Received cmd_vel -> linear.x: {msg.linear.x:.2f}, angular.z: {msg.angular.z:.2f}'
        )


def main(args=None):
    rclpy.init(args=args)
    node = CmdVelSubscriber()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()