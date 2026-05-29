import rclpy
from rclpy.node import Node
from std_msgs.msg import String


class Publisher(Node):

    def init(self):
        super().init('publisher')

        self.publisher_ = self.create_publisher(String, 'topic', 10)

        timer_period = 1.0
        self.timer = self.create_timer(timer_period, self.timer_callback)

        self.i = 0

    def timer_callback(self):
        msg = String()

        msg.data = f'Hello ROS2 {self.i}'

        self.publisher_.publish(msg)

        self.get_logger().info(f'Publishing: {msg.data}')

        self.i += 1


def main(args=None):
    rclpy.init(args=args)

    publisher = Publisher()

    rclpy.spin(publisher)

    publisher.destroy_node()
    rclpy.shutdown()


if name == 'main':
    main()