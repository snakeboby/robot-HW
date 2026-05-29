[29.05.2026 1:58] Andrey Chubenko: import rclpy
from rclpy.node import Node

from nav_msgs.msg import OccupancyGrid
from nav_msgs.msg import Path
from geometry_msgs.msg import PoseStamped

from std_srvs.srv import Empty

import heapq
import math
import numpy as np


class AStarPlanner(Node):

    def init(self):

        super().init('astar_planner')

        self.map_sub = self.create_subscription(
            OccupancyGrid,
            '/map',
            self.map_callback,
            10
        )

        self.path_pub = self.create_publisher(
            Path,
            '/planned_path',
            10
        )

        self.service = self.create_service(
            Empty,
            '/plan_path',
            self.plan_callback
        )

        self.map_data = None

        self.width = 0
        self.height = 0
        self.resolution = 0.05

    def map_callback(self, msg):

        self.width = msg.info.width
        self.height = msg.info.height
        self.resolution = msg.info.resolution

        self.map_data = np.array(
            msg.data
        ).reshape(
            (self.height, self.width)
        )

    def heuristic(self, a, b):

        return math.sqrt(
            (a[0] - b[0])**2 +
            (a[1] - b[1])**2
        )

    def astar(self, start, goal):

        neighbors = [
            (0,1),
            (1,0),
            (0,-1),
            (-1,0)
        ]

        close_set = set()

        came_from = {}

        gscore = {
            start: 0
        }

        fscore = {
            start: self.heuristic(start, goal)
        }

        open_heap = []

        heapq.heappush(
            open_heap,
            (fscore[start], start)
        )

        while open_heap:

            current = heapq.heappop(
                open_heap
            )[1]

            if current == goal:

                path = []

                while current in came_from:

                    path.append(current)
                    current = came_from[current]

                return path[::-1]

            close_set.add(current)

            for i, j in neighbors:

                neighbor = (
                    current[0] + i,
                    current[1] + j
                )

                tentative_g = gscore[current] + 1

                if (
                    neighbor[0] < 0 or
                    neighbor[0] >= self.width or
                    neighbor[1] < 0 or
                    neighbor[1] >= self.height
                ):
                    continue

                if self.map_data[
                    neighbor[1]
                ][neighbor[0]] > 50:
                    continue

                if (
                    neighbor in close_set and
                    tentative_g >= gscore.get(
                        neighbor,
                        0
                    )
                ):
                    continue

                if (
                    tentative_g <
                    gscore.get(
                        neighbor,
                        float('inf')
                    )
                ):

                    came_from[neighbor] = current

                    gscore[neighbor] = tentative_g

                    fscore[neighbor] = (
                        tentative_g +
                        self.heuristic(
                            neighbor,
                            goal
                        )
                    )

                    heapq.heappush(
                        open_heap,
                        (
                            fscore[neighbor],
                            neighbor
                        )
                    )

        return []

    def plan_callback(self, request, response):

        if self.map_data is None:
            self.get_logger().info(
                'No map yet'
            )
            return response

        start = (200, 200)
        goal = (300, 300)

        path = self.astar(
            start,
            goal
        )

        msg = Path()

        msg.header.frame_id = 'map'

        for p in path:
[29.05.2026 1:58] Andrey Chubenko: pose = PoseStamped()

            pose.pose.position.x = (
                p[0] * self.resolution
            )

            pose.pose.position.y = (
                p[1] * self.resolution
            )

            msg.poses.append(pose)

        self.path_pub.publish(msg)

        self.get_logger().info(
            f'Path length: {len(path)}'
        )

        return response


def main(args=None):

    rclpy.init(args=args)

    node = AStarPlanner()

    rclpy.spin(node)

    node.destroy_node()
    rclpy.shutdown()


if name == 'main':
    main()