import random
import time
import math
import pygame

class Obstacle:
    def __init__(self, x, y, kind, image, road_width=80, road_height=80, duration=None):
        """
        road_width  -> how wide the obstacle blocks (X direction)
        road_height -> how tall the obstacle blocks (Y direction)
        """
        self.x = x
        self.y = y
        self.kind = kind
        self.image = image
        self.duration = duration
        self.spawn_time = time.time()
        self.rect = pygame.Rect(x - road_width//2, y - road_height//2, road_width, road_height)
        self.blocked_edges = []

    def expired(self):
        if self.duration is None:
            return False
        return (time.time() - self.spawn_time) > self.duration


class ObstacleManager:
    MAX_OBSTACLES = 15

    def __init__(self, graph, player_pos, goal_node, images):
        self.graph = graph
        self.player_pos = player_pos
        self.goal_node = goal_node
        self.images = images  # store images here
        self.obstacles = []
        self.last_spawn_time = 0
        self.spawn_cooldown = 3.0  # seconds

    # ---------------- UTILITIES ----------------
    def distance_xy(self, x1, y1, x2, y2):
        return math.hypot(x2 - x1, y2 - y1)

    def node_to_world(self, node_id):
        data = self.graph.nodes[node_id]
        return data["x"], data["y"]

    def block_edges_for_obstacle(self, obs):
        for u, neighbors in self.graph.original_edges.items():
            x1, y1 = self.graph.nodes[u]["x"], self.graph.nodes[u]["y"]
            for v, _ in neighbors:
                x2, y2 = self.graph.nodes[v]["x"], self.graph.nodes[v]["y"]
                mx, my = (x1 + x2)/2, (y1 + y2)/2
                points_to_check = [(x1, y1), (x2, y2), (mx, my)]
                if any(obs.rect.collidepoint(px, py) for px, py in points_to_check):
                    self.graph.block_edge(u, v)
                    if (u, v) not in obs.blocked_edges:
                        obs.blocked_edges.append((u, v))

    def get_blocked_nodes(self, obs):
        blocked = []
        ox, oy = obs.x, obs.y
        for node_id, data in self.graph.nodes.items():
            nx, ny = data["x"], data["y"]
            if obs.rect.collidepoint(nx, ny):
                blocked.append(node_id)
        return blocked

    def safe_position(self, x, y):
        # not near player
        if self.distance_xy(x, y, self.player_pos.x, self.player_pos.y) < 150:
            return False
        # not near goal
        gx, gy = self.node_to_world(self.goal_node)
        if self.distance_xy(x, y, gx, gy) < 150:
            return False
        return True

    # ---------------- SPAWNING ----------------
    def spawn_obstacle(self, player_pos, is_walkable_func=None):
        if len(self.obstacles) >= self.MAX_OBSTACLES:
            return

        # Filter nodes: walkable, not near player/goal, not occupied
        available_nodes = []
        for node in self.graph.nodes:
            x, y = self.node_to_world(node)
            if self.distance_xy(x, y, player_pos.x, player_pos.y) < 150:
                continue
            if not self.safe_position(x, y):
                continue
            if any(self.distance_xy(x, y, o.x, o.y) < 80 for o in self.obstacles):
                continue
            if is_walkable_func and not is_walkable_func(x, y):
                continue
            available_nodes.append(node)

        if not available_nodes:
            return

        selected_node = random.choice(available_nodes)
        x, y = self.node_to_world(selected_node)
        obstacle_type = random.choice(["bees", "car", "construction"])
        duration = 10 if obstacle_type == "bees" else 20 if obstacle_type == "car" else None

        obs = Obstacle(x, y, obstacle_type, self.images[obstacle_type], road_width=80, road_height=80, duration=duration)
        self.obstacles.append(obs)

        # Ensure obstacle fully covers walkable road
        if is_walkable_func:
            self.ensure_obstacle_on_walkable(obs, is_walkable_func)

        self.apply_all_blocks()

        # Remove if blocks all paths
        if not self.path_still_exists():
            self.obstacles.pop()
            self.apply_all_blocks()

    def ensure_obstacle_on_walkable(self, obs, is_walkable_func):
        obs_rect = obs.rect
        safe = True
        for dx in range(0, obs_rect.width, 10):
            for dy in range(0, obs_rect.height, 10):
                px = obs_rect.left + dx
                py = obs_rect.top + dy
                if not is_walkable_func(px, py):
                    safe = False
                    break
            if not safe:
                break
        if not safe:
            closest_node = None
            min_dist = float("inf")
            for node_id, data in self.graph.nodes.items():
                nx, ny = data["x"], data["y"]
                fits = True
                for dx2 in range(-obs_rect.width//2, obs_rect.width//2, 10):
                    for dy2 in range(-obs_rect.height//2, obs_rect.height//2, 10):
                        if not is_walkable_func(nx + dx2, ny + dy2):
                            fits = False
                            break
                    if not fits:
                        break
                if fits:
                    dist = (nx - obs.x)**2 + (ny - obs.y)**2
                    if dist < min_dist:
                        min_dist = dist
                        closest_node = (nx, ny)
            if closest_node:
                obs.x, obs.y = closest_node
                obs.rect.topleft = (obs.x - obs_rect.width//2, obs.y - obs_rect.height//2)

    def apply_all_blocks(self):
        """Utility to sync the graph state with current obstacles"""
        self.graph.reset_edges()
        for obs in self.obstacles:
            blocked_nodes = self.get_blocked_nodes(obs)
            for node_id in blocked_nodes:
                self.graph.block_node(node_id)
            self.block_edges_for_obstacle(obs)

    # ---------------- UPDATE ----------------
    def update(self, player_pos, is_walkable_func=None):
        now = time.time()
        self.graph.reset_edges()
        if hasattr(self.graph, "unblock_all_nodes"):
            self.graph.unblock_all_nodes()

        # Spawn new obstacle if cooldown passed
        if now - self.last_spawn_time > self.spawn_cooldown:
            self.spawn_obstacle(player_pos,is_walkable_func)
            self.last_spawn_time = now

        # Remove expired obstacles
        self.obstacles = [o for o in self.obstacles if not o.expired()]

        # Re-block nodes and edges for all obstacles
        for obs in self.obstacles:
            self.block_edges_for_obstacle(obs)
            blocked_nodes = self.get_blocked_nodes(obs)
            for node_id in blocked_nodes:
                self.graph.block_node(node_id)

    def path_still_exists(self):
        """Checks if a valid path exists using the current modified graph"""
        start_node = self.get_current_node_id()
        if not start_node: 
            return True

        visited = {start_node}
        queue = [start_node]
        while queue:
            curr = queue.pop(0)
            if curr == self.goal_node:
                return True
            for neighbor, cost in self.graph.neighbors(curr):
                if neighbor not in visited and cost != math.inf:
                    visited.add(neighbor)
                    queue.append(neighbor)
        return False

    def get_current_node_id(self):
        min_dist = float('inf')
        closest = None
        for node_id, data in self.graph.nodes.items():
            d = self.distance_xy(self.player_pos.x, self.player_pos.y, data['x'], data['y'])
            if d < min_dist:
                min_dist = d
                closest = node_id
        return closest

    # ---------------- DRAW ----------------
    def draw(self, surface, camera_pos):
        for obs in self.obstacles:
            img = self.images[obs.kind]
            surface.blit(
                img,
                (obs.x - camera_pos.x - img.get_width() // 2,
                 obs.y - camera_pos.y - img.get_height() // 2)
            )
