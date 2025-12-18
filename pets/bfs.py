from collections import deque
from pets.base_pet import BasePet

class BFSPet(BasePet):
    def __init__(self, graph, stats_manager, name="BFS"):
        super().__init__(name, graph, stats_manager)

    def suggest_next(self, start, goal):
        """
        Suggests the next node to move towards from start to goal using BFS.
        """
        self.reset()

        queue = deque()
        queue.append(start)
        came_from = {start: None}
        self.visited.add(start)

        # BFS search
        while queue:
            current = queue.popleft()

            if current == goal:
                break

            for neighbor, _ in self.graph.neighbors(current):
                if neighbor not in came_from:
                    came_from[neighbor] = current
                    queue.append(neighbor)
                    self.visited.add(neighbor)

        # If goal not reached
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

        # Simply return the next node
        next_node = path[1] if len(path) > 1 else goal
        return next_node
