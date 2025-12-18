import math
import heapq
from pets.base_pet import BasePet  # assuming same base class

class GreedyPet(BasePet):
    def __init__(self, graph, stats_manager, goal):
        super().__init__("Greedy", graph, stats_manager)  # proper super constructor call
        self.goal = goal  # store goal

    def heuristic(self, node):
        # Euclidean distance
        x1, y1 = self.graph.get_position(node)
        x2, y2 = self.graph.get_position(self.goal)
        return math.sqrt((x1 - x2)**2 + (y1 - y2)**2)

    def suggest_next(self, start, goal):
        self.reset()
        self.goal = goal  # update goal dynamically

        frontier = []
        # In Greedy BFS, priority = heuristic only
        heapq.heappush(frontier, (self.heuristic(start), start))

        came_from = {start: None}
        visited = set()

        while frontier:
            _, current = heapq.heappop(frontier)

            if current == goal:
                break

            visited.add(current)

            for neighbor, cost in self.graph.neighbors(current):
                if neighbor in visited:
                    continue
                heapq.heappush(frontier, (self.heuristic(neighbor), neighbor))
                if neighbor not in came_from:
                    came_from[neighbor] = current

        # If no path found
        if goal not in came_from:
            self.last_message = f"No path found from {start} to {goal}."
            return None

        # Reconstruct path
        path = []
        node = goal
        while node is not None:
            path.append(node)
            node = came_from[node]
        path.reverse()
        self.path = path

        if len(path) < 2:
            self.last_message = f"You're already at {goal}!"
            return None

        next_node = path[1]  # next suggested node
        self.last_message = f"From {start}, go to {next_node}."

        return next_node
