import math
import json
class Graph:
    def __init__(self):
        self.adjacency_list = {}
        self.original_edges = {}
        self.node_positions = {}
        self.nodes = {}  # <-- add this
        self.start = None
        self.goal = None

    def add_node(self, node, x=None, y=None):
        if node not in self.adjacency_list:
            self.adjacency_list[node] = []
            self.original_edges[node] = []
        
        if x is not None and y is not None:
            self.node_positions[node] = (x, y)
            self.nodes[node] = {"x": x, "y": y}  # <-- also update nodes dict

    def add_edge(self, from_node, to_node, cost=1):
        self.adjacency_list[from_node].append((to_node, cost))
        self.original_edges[from_node].append((to_node, cost))

    def neighbors(self, node):
        return self.adjacency_list.get(node, [])

    def get_position(self, node):
        return self.node_positions[node]

    # ---------- Obstacle handling ----------
    def remove_edge(self, from_node, to_node):
        if from_node in self.adjacency_list:
            self.adjacency_list[from_node] = [
                (n, c) for (n, c) in self.adjacency_list[from_node] if n != to_node
            ]

    def increase_cost(self, u, v, extra_cost):
        self.adjacency_list[u] = [
            (n, c + extra_cost) if n == v else (n, c)
            for n, c in self.adjacency_list[u]
        ]

    def block_edge(self, from_node, to_node):
        if from_node in self.adjacency_list:
            self.adjacency_list[from_node] = [
                (n, math.inf) if n == to_node else (n, c)
                for n, c in self.adjacency_list[from_node]
            ]

    def reset_edges(self):
        self.adjacency_list = {
            k: list(v) for k, v in self.original_edges.items()
        }
        
        
    def load_from_json(self, path):
        import json
        with open(path, "r") as f:
            data = json.load(f)

        # --- Nodes ---
        for node_id, pos in data["nodes"].items():
            self.add_node(node_id, pos.get("x"), pos.get("y"))

        # --- Edges ---
        for edge in data["edges"]:
            # Your JSON uses lists: [from_node, to_node, cost]
            from_node, to_node = edge[0], edge[1]
            cost = edge[2] if len(edge) > 2 else 1
            self.add_edge(from_node, to_node, cost)

        # --- Start & Goal ---
        self.start = data.get("start")
        self.goal = data.get("goal")

