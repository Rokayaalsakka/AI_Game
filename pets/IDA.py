from pets.base_pet import BasePet
import heapq
import math


class IDAStarPet(BasePet):
    def __init__(self, graph, stats_manager, goal):
        super().__init__("IDA*", graph, stats_manager)
        self.goal = goal  # store goal

    def heuristic(self, node):
        x1, y1 = self.graph.get_position(node)
        x2, y2 = self.graph.get_position(self.goal)
        return math.sqrt((x1 - x2)**2 + (y1 - y2)**2)

    def suggest_next(self, start, goal):
        self.reset()
        self.goal = goal  # update goal dynamically

        path = self.ida_star(start, goal)

        if not path:
            self.last_message = f"No path found from {start} to {goal}."
            return None

        self.path = path

        if len(path) < 2:
            self.last_message = f"You're already at {goal}!"
            return None

        next_node = path[1]
        self.last_message = (
            f"From {start}, go to {next_node}. "
            f"IDA* found an optimal path to {goal}."
        )

        return next_node

    def ida_star(self, start, goal):
        threshold = self.heuristic(start)

        def search(path, g, threshold):
            current = path[-1]
            self.visited.add(current)

            f = g + self.heuristic(current)
            if f > threshold:
                return f

            if current == goal:
                return path

            min_threshold = float('inf')

            for neighbor, cost in self.graph.neighbors(current):
                if cost == float('inf'):
                    continue
                if neighbor in path:
                    continue

                path.append(neighbor)
                result = search(path, g + cost, threshold)

                if isinstance(result, list):
                    return result

                if result < min_threshold:
                    min_threshold = result

                path.pop()

            return min_threshold

        while True:
            result = search([start], 0, threshold)
            if isinstance(result, list):
                return result
            if result == float('inf'):
                return None
            threshold = result
