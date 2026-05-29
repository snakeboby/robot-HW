[29.05.2026 1:51] Andrey Chubenko: import rclpy
from rclpy.node import Node

from sensor_msgs.msg import LaserScan
from nav_msgs.msg import OccupancyGrid
from nav_msgs.msg import Odometry

import numpy as np
import math


class CustomSLAM(Node):

    def init(self):

        super().init('custom_slam')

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

        self.map_pub = self.create_publisher(
            OccupancyGrid,
            '/map',
            10
        )

        self.timer = self.create_timer(
            0.5,
            self.publish_map
        )

        # map params

        self.width = 400
        self.height = 400
        self.resolution = 0.05

        self.origin_x = -10.0
        self.origin_y = -10.0

        self.log_odds = np.zeros(
            (self.height, self.width)
        )

        self.l_occ = 0.85
        self.l_free = -0.4

        self.robot_x = 0.0
        self.robot_y = 0.0
        self.robot_yaw = 0.0

        self.latest_scan = None

    def odom_callback(self, msg):

        self.robot_x = msg.pose.pose.position.x
        self.robot_y = msg.pose.pose.position.y

        q = msg.pose.pose.orientation

        siny = 2.0 * (q.w * q.z + q.x * q.y)
        cosy = 1.0 - 2.0 * (q.y * q.y + q.z * q.z)

        self.robot_yaw = math.atan2(siny, cosy)

    def scan_callback(self, msg):

        self.latest_scan = msg

        angle = msg.angle_min

        for r in msg.ranges:

            if math.isinf(r):
                angle += msg.angle_increment
                continue

            world_x = self.robot_x + r * math.cos(
                self.robot_yaw + angle
            )

            world_y = self.robot_y + r * math.sin(
                self.robot_yaw + angle
            )

            start_x, start_y = self.world_to_map(
                self.robot_x,
                self.robot_y
            )

            end_x, end_y = self.world_to_map(
                world_x,
                world_y
            )

            cells = self.bresenham(
                start_x,
                start_y,
                end_x,
                end_y
            )

            for cell in cells[:-1]:

                x, y = cell

                if self.in_map(x, y):
                    self.log_odds[y][x] += self.l_free

            if self.in_map(end_x, end_y):
                self.log_odds[end_y][end_x] += self.l_occ

            angle += msg.angle_increment

    def publish_map(self):

        msg = OccupancyGrid()

        msg.header.frame_id = 'map'

        msg.info.resolution = self.resolution
        msg.info.width = self.width
        msg.info.height = self.height

        msg.info.origin.position.x = self.origin_x
        msg.info.origin.position.y = self.origin_y

        data = []

        for y in range(self.height):

            for x in range(self.width):

                l = self.log_odds[y][x]

                p = 1.0 - 1.0 / (1.0 + math.exp(l))

                occ = int(p * 100)

                data.append(occ)

        msg.data = data

        self.map_pub.publish(msg)

        self.get_logger().info('Map published')

    def world_to_map(self, wx, wy):

        mx = int(
            (wx - self.origin_x) / self.resolution
        )

        my = int(
            (wy - self.origin_y) / self.resolution
        )

        return mx, my

    def in_map(self, x, y):

        return (
            0 <= x < self.width and
            0 <= y < self.height
        )

    def bresenham(self, x0, y0, x1, y1):

        cells = []

        dx = abs(x1 - x0)
        dy = abs(y1 - y0)

        x = x0
        y = y0

        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1

        if dx > dy:

            err = dx / 2.0

            while x != x1:

                cells.append((x, y))

                err -= dy
[29.05.2026 1:51] Andrey Chubenko: if err < 0:
                    y += sy
                    err += dx

                x += sx

        else:

            err = dy / 2.0

            while y != y1:

                cells.append((x, y))

                err -= dx

                if err < 0:
                    x += sx
                    err += dy

                y += sy

        cells.append((x1, y1))

        return cells


def main(args=None):

    rclpy.init(args=args)

    node = CustomSLAM()

    rclpy.spin(node)

    node.destroy_node()
    rclpy.shutdown()


if name == 'main':
    main()