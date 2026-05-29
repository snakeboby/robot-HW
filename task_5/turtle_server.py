import rclpy
from rclpy.node import Node

from std_srvs.srv import Empty
from turtlesim.srv import Spawn


class TurtleServer(Node):

    def init(self):
        super().init('turtle_server')

        self.service = self.create_service(
            Empty,
            'spawn_random_turtle',
            self.spawn_callback
        )

        self.spawn_client = self.create_client(
            Spawn,
            '/spawn'
        )

        self.get_logger().info('Service Server started')

    def spawn_callback(self, request, response):

        while not self.spawn_client.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('Waiting for /spawn service...')

        req = Spawn.Request()

        req.x = 3.0
        req.y = 3.0
        req.theta = 0.0
        req.name = 'new_turtle'

        future = self.spawn_client.call_async(req)

        self.get_logger().info('New turtle spawned')

        return response


def main(args=None):
    rclpy.init(args=args)

    node = TurtleServer()

    rclpy.spin(node)

    node.destroy_node()
    rclpy.shutdown()


if name == 'main':
    main()