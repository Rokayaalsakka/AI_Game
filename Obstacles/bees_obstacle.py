from Obstacles.base_obstacle import BaseObstacle

class BeesObstacle(BaseObstacle):
    def __init__(self, graph, u, v):
        super().__init__(graph, "bees")
        self.u = u
        self.v = v

    def apply(self):
        self.graph.increase_cost(self.u, self.v, extra_cost=5)

    def clear(self):
        self.graph.reset_edges()

    def affected_nodes(self):
        return {self.u, self.v}
