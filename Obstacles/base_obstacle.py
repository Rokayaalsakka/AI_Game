# obstacles/base_obstacle.py

from abc import ABC, abstractmethod

class BaseObstacle(ABC):
    def __init__(self, graph, obstacle_type):
        self.graph = graph
        self.type = obstacle_type   # <-- ADD THIS

    @abstractmethod
    def apply(self):
        pass

    @abstractmethod
    def clear(self):
        pass

    @abstractmethod
    def affected_nodes(self):
        """Return a set of nodes affected by this obstacle"""
        pass
