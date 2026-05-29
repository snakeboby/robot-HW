import rclpy
from rclpy.node import Node

from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
from nav_msgs.msg import Path

import math


class FuzzyController(Node):

    def init(self):

        super().init('fuzzy_controller')

        self.cmd_pub = self.create_publisher(
            Twist,
            '/cmd_vel',
            10
        )

        self.odom_sub = self.create_subscription(
            Odometry,
            '/odom',
            self.odom_callback,
            10
        )

        self.path_sub = self.create_subscription(
            Path,
            '/planned_path',
            self.path_callback,
            10
        )

        self.timer = self.create_timer(
            0.1,
            self.control_loop
        )

        self.robot_x = 0.0
        self.robot_y = 0.0
        self.robot_yaw = 0.0

        self.path = []

    def odom_callback(self, msg):

        self.robot_x = msg.pose.pose.position.x
        self.robot_y = msg.pose.pose.position.y

        q = msg.pose.pose.orientation

        siny = 2.0 * (
            q.w * q.z +
            q.x * q.y
        )

        cosy = 1.0 - 2.0 * (
            q.y * q.y +
            q.z * q.z
        )

        self.robot_yaw = math.atan2(
            siny,
            cosy
        )

    def path_callback(self, msg):

        self.path = msg.poses

    def fuzzy_control(
        self,
        distance,
        angle_error
    ):

        linear = max(
            0.0,
            min(0.4, distance)
        )

        angular = angle_error

        return linear, angular

    def control_loop(self):

        if len(self.path) == 0:
            return

        target = self.path[0]

        tx = target.pose.position.x
        ty = target.pose.position.y

        dx = tx - self.robot_x
        dy = ty - self.robot_y

        distance = math.sqrt(
            dx*dx + dy*dy
        )

        target_angle = math.atan2(
            dy,
            dx
        )

        angle_error = (
            target_angle -
            self.robot_yaw
        )

        linear, angular = self.fuzzy_control(
            distance,
            angle_error
        )

        msg = Twist()

        msg.linear.x = linear
        msg.angular.z = angular

        self.cmd_pub.publish(msg)

        self.get_logger().info(
            f'D={distance:.2f} '
            f'A={angle_error:.2f}'
        )


def main(args=None):

    rclpy.init(args=args)

    node = FuzzyController()

    rclpy.spin(node)

    node.destroy_node()
    rclpy.shutdown()


if name == 'main':
    main()