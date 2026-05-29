import rclpy
from rclpy.node import Node

from std_srvs.srv import Empty


class TurtleClient(Node):

    def init(self):
        super().init('turtle_client')

        self.client = self.create_client(
            Empty,
            'spawn_random_turtle'
        )

        while not self.client.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('Waiting for service...')

        request = Empty.Request()

        future = self.client.call_async(request)

        self.get_logger().info('Service called')


def main(args=None):
    rclpy.init(args=args)

    node = TurtleClient()

    rclpy.spin_once(node, timeout_sec=2)

    node.destroy_node()
    rclpy.shutdown()


if name == 'main':
    main()