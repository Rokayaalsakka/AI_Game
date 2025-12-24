from Obstacles.base_obstacle import BaseObstacle

class ConstructionObstacle(BaseObstacle):
    def __init__(self, graph, u, v):
        super().__init__(graph, "construction")   
        self.u = u
        self.v = v

    def apply(self):
        self.graph.increase_cost(self.u, self.v, extra_cost=100)

    def clear(self):
        pass  

    def affected_nodes(self):               
        return {self.u, self.v}
