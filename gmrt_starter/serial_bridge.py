import time
import serial
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from std_msgs.msg import Bool


class SerialBridge(Node):
    def __init__(self):
        super().__init__('serial_bridge')
        self.declare_parameter('port', '/dev/ttyUSB0')
        self.declare_parameter('baud', 115200)

        port = self.get_parameter('port').value
        baud = self.get_parameter('baud').value

        self.ser = serial.Serial(port, baud, timeout=0.05)
        time.sleep(2.0)  # Wait for Arduino Uno auto-reset
        self.get_logger().info(f'Connected to Arduino on {port} @ {baud} baud')

        self.last_send = 0.0
        self.obstacle_active = False

        self.subscription = self.create_subscription(
            Twist,
            'cmd_vel',
            self.cmd_vel_callback,
            10
        )
        self.obstacle_pub = self.create_publisher(Bool, 'obstacle_detected', 10)
        self.read_timer = self.create_timer(0.05, self.read_serial)

    def cmd_vel_callback(self, msg: Twist):
        now = time.monotonic()
        if now - self.last_send < 0.1:  # 10 Hz cap
            return
        self.last_send = now

        # Force 0.00 if E-Stop is active
        v = 0.0 if self.obstacle_active else msg.linear.x
        w = 0.0 if self.obstacle_active else msg.angular.z
        line = f'{v:.2f},{w:.2f}\n'
        self.ser.write(line.encode('ascii'))

    def read_serial(self):
        while self.ser.in_waiting > 0:
            raw = self.ser.readline().decode('ascii', errors='ignore').strip()
            if raw.startswith('OBS:'):
                detected = (raw == 'OBS:1')
                if detected != self.obstacle_active:
                    self.obstacle_active = detected
                    if detected:
                        self.get_logger().warn('OBSTACLE DETECTED! E-Stop active.')
                    else:
                        self.get_logger().info('Path clear. E-Stop released.')

                msg = Bool()
                msg.data = detected
                self.obstacle_pub.publish(msg)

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
