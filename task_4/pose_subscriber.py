import rclpy
from rclpy.node import Node

from turtlesim.msg import Pose


class PoseSubscriber(Node):

    def init(self):
        super().init('pose_subscriber')

        self.subscription = self.create_subscription(
            Pose,
            '/turtle1/pose',
            self.pose_callback,
            10
        )

    def pose_callback(self, msg):
        self.get_logger().info(
            f'X: {msg.x:.2f} '
            f'Y: {msg.y:.2f} '
            f'Theta: {msg.theta:.2f}'
        )


def main(args=None):
    rclpy.init(args=args)

    node = PoseSubscriber()

    rclpy.spin(node)

    node.destroy_node()
    rclpy.shutdown()


if name == 'main':
    main()