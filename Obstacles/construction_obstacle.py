from Obstacles.base_obstacle import BaseObstacle

class ConstructionObstacle(BaseObstacle):
    def __init__(self, graph, u, v):
        super().__init__(graph, "construction")   # <-- EDIT
        self.u = u
        self.v = v

    def apply(self):
        self.graph.increase_cost(self.u, self.v, extra_cost=100)

    def clear(self):
        pass  # permanent

    def affected_nodes(self):                     # <-- ADD
        return {self.u, self.v}
