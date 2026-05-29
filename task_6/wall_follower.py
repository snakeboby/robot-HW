import rclpy
from rclpy.node import Node

from sensor_msgs.msg import LaserScan
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry

import math


class WallFollower(Node):

    def init(self):
        super().init('wall_follower')

        self.publisher_ = self.create_publisher(
            Twist,
            '/cmd_vel',
            10
        )

        self.scan_sub = self.create_subscription(
            LaserScan,
            '/scan',
            self.scan_callback,
            10
        )

        self.odom_sub = self.create_subscription(
            Odometry,
            '/odom',
            self.odom_callback,
            10
        )

        self.timer = self.create_timer(0.1, self.control_loop)

        self.state = 'find_wall'

        self.front_dist = 999.0
        self.right_dist = 999.0

        self.path = []

    def scan_callback(self, msg):

        self.front_dist = min(
            min(msg.ranges[0:20]),
            min(msg.ranges[340:359])
        )

        self.right_dist = min(msg.ranges[250:290])

    def odom_callback(self, msg):

        x = msg.pose.pose.position.x
        y = msg.pose.pose.position.y

        self.path.append((x, y))

        self.get_logger().info(
            f'PATH POINT: x={x:.2f}, y={y:.2f}'
        )

    def control_loop(self):

        msg = Twist()

        # FSM

        if self.state == 'find_wall':

            msg.linear.x = 0.2
            msg.angular.z = -0.3

            if self.front_dist < 0.7:
                self.state = 'turn_left'

        elif self.state == 'turn_left':

            msg.angular.z = 0.5

            if self.front_dist > 1.0:
                self.state = 'follow_wall'

        elif self.state == 'follow_wall':

            msg.linear.x = 0.25

            error = 0.6 - self.right_dist

            msg.angular.z = error

            if self.front_dist < 0.5:
                self.state = 'turn_left'

        self.publisher_.publish(msg)


def main(args=None):

    rclpy.init(args=args)

    node = WallFollower()

    rclpy.spin(node)

    node.destroy_node()
    rclpy.shutdown()


if name == 'main':
    main()