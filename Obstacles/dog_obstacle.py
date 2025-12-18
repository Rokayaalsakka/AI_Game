from Obstacles.base_obstacle import BaseObstacle

class DogObstacle(BaseObstacle):
    def __init__(self, graph, u, v):
        super().__init__(graph, "dog")   # <-- EDIT
        self.u = u
        self.v = v

    def apply(self):
        self.graph.remove_edge(self.u, self.v)

    def clear(self):
        self.graph.reset_edges()

    def affected_nodes(self):            # <-- ADD
        return {self.u, self.v}
