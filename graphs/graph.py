import math

class Graph:
    def __init__(self):
        # adjacency_list[node] = list of (neighbor, cost)
        self.adjacency_list = {}
        self.original_edges = {}

        # node_positions[node] = (x, y)
        self.node_positions = {}

    def add_node(self, node, x=None, y=None):
        if node not in self.adjacency_list:
            self.adjacency_list[node] = []
            self.original_edges[node] = []

        if x is not None and y is not None:
            self.node_positions[node] = (x, y)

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
