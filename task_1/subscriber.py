import rclpy
from rclpy.node import Node
from std_msgs.msg import String


class Subscriber(Node):

    def init(self):
        super().init('subscriber')

        self.subscription = self.create_subscription(
            String,
            'topic',
            self.listener_callback,
            10
        )

    def listener_callback(self, msg):
        self.get_logger().info(f'Received: {msg.data}')


def main(args=None):
    rclpy.init(args=args)

    subscriber = Subscriber()

    rclpy.spin(subscriber)

    subscriber.destroy_node()
    rclpy.shutdown()


if name == 'main':
    main()