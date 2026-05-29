import rclpy
from rclpy.node import Node

from geometry_msgs.msg import Twist


class MovePublisher(Node):

    def init(self):
        super().init('move_publisher')

        self.publisher_ = self.create_publisher(
            Twist,
            '/turtle1/cmd_vel',
            10
        )

        self.timer = self.create_timer(0.1, self.move_turtle)

        self.counter = 0

    def move_turtle(self):
        msg = Twist()

        if self.counter < 50:
            msg.linear.x = 2.0
            msg.angular.z = 0.0
        else:
            msg.linear.x = 0.0
            msg.angular.z = 1.5

        self.publisher_.publish(msg)

        self.counter += 1

        if self.counter > 70:
            self.counter = 0


def main(args=None):
    rclpy.init(args=args)

    node = MovePublisher()

    rclpy.spin(node)

    node.destroy_node()
    rclpy.shutdown()


if name == 'main':
    main()