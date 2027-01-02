import time
import serial
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist


class SerialBridge(Node):
    def __init__(self):
        super().__init__('serial_bridge')
        self.declare_parameter('port', '/dev/ttyUSB0')
        self.declare_parameter('baud', 115200)

        port = self.get_parameter('port').value
        baud = self.get_parameter('baud').value

        self.ser = serial.Serial(port, baud, timeout=0.1)
        time.sleep(2.0)  # Wait for Arduino Uno auto-reset on serial open
        self.get_logger().info(f'Connected to Arduino on {port} @ {baud} baud')

        self.last_send = 0.0
        self.subscription = self.create_subscription(
            Twist,
            'cmd_vel',
            self.cmd_vel_callback,
            10
        )

    def cmd_vel_callback(self, msg: Twist):
        now = time.monotonic()
        if now - self.last_send < 0.1:  # 10 Hz cap for smooth OLED refresh
            return
        self.last_send = now

        line = f'{msg.linear.x:.2f},{msg.angular.z:.2f}\n'
        self.ser.write(line.encode('ascii'))

    def destroy_node(self):
        if hasattr(self, 'ser') and self.ser.is_open:
            self.ser.close()
        super().destroy_node()


def main(args=None):
    rclpy.init(args=args)
    node = SerialBridge()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
