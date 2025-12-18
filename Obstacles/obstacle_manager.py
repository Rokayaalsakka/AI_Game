import random
import time
from Obstacles.bees_obstacle import BeesObstacle
from Obstacles.dog_obstacle import DogObstacle
from Obstacles.construction_obstacle import ConstructionObstacle
import math

class ObstacleManager:
    def __init__(self, graph, goal_node, safe_radius=1.0):
        """
        :param graph: Your Graph instance
        :param goal_node: The node to avoid placing obstacles around
        :param safe_radius: Radius around goal to avoid obstacles (in same units as x, y)
        """
        self.graph = graph
        self.goal_node = goal_node
        self.safe_radius = safe_radius
        self.active = []
        self.running = False

    def distance(self, node1, node2):
        x1, y1 = self.graph.get_position(node1)
        x2, y2 = self.graph.get_position(node2)
        return math.hypot(x2 - x1, y2 - y1)

    def safe_to_place(self, node, player_pos=None):
        # Don't place obstacle directly on goal
        if node == self.goal_node:
            return False
        # Don't place obstacle too close to goal
        if self.distance(node, self.goal_node) <= self.safe_radius:
            return False
        # Don't place obstacle on the player's current position
        if player_pos is not None and node == player_pos:
            return False
        return True

    def spawn_random(self, player_pos=None):
        # Get all nodes except those too close to goal
        valid_nodes = [n for n in self.graph.adjacency_list if self.safe_to_place(n, player_pos)]
        if len(valid_nodes) < 2:
            print("Not enough safe nodes to spawn obstacles.")
            return
        
        node1, node2 = random.sample(valid_nodes, 2)

        obstacle_type = random.choice(["bees", "dog", "construction"])

        if obstacle_type == "bees":
            obs = BeesObstacle(self.graph, node1, node2)
        elif obstacle_type == "dog":
            obs = DogObstacle(self.graph, node1, node2)
        else:
            obs = ConstructionObstacle(self.graph, node1, node2)

        obs.apply()
        self.active.append(obs)

    def start_random_spawning(self, min_delay=1, max_delay=10):
        self.running = True
        while self.running:
            delay = random.uniform(min_delay, max_delay)
            time.sleep(delay)
            self.spawn_random()

    def stop_random_spawning(self):
        self.running = False

    def clear_all(self):
        for obs in self.active:
            obs.clear()
        self.active.clear()
