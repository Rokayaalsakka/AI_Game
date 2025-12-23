from collections import deque
from pets.base_pet import BasePet

class BFSPet(BasePet):
    def __init__(self, graph, stats_manager, name="BFS"):
        super().__init__(name, graph, stats_manager)

    def suggest_next(self, start, goal):
        """
        Suggests the next node to move towards from start to goal using BFS.
        Dynamically adapts to blocked nodes.
        """
        self.reset()  # clear visited & path

        from collections import deque
        queue = deque([start])
        came_from = {start: None}
        self.visited.add(start)

        while queue:
            current = queue.popleft()
            if current == goal:
                break

            for neighbor, cost in self.graph.neighbors(current):
                # Skip blocked edges or blocked nodes
                if cost == float('inf') or len(self.graph.neighbors(neighbor)) == 0:
                    continue
                if neighbor not in came_from:
                    came_from[neighbor] = current
                    queue.append(neighbor)
                    self.visited.add(neighbor)

        if goal not in came_from:
            # No path exists
            self.last_message = f"No path found from {start} to {goal}."
            self.path = []  # reset path
            return None

        # Reconstruct path dynamically
        path = []
        node = goal
        while node is not None:
            path.append(node)
            node = came_from[node]
        path.reverse()
        self.path = path

        # Return the next node dynamically
        next_node = path[1] if len(path) > 1 else goal
        return next_node

