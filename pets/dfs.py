from pets.base_pet import BasePet

class DFSPet(BasePet):
    def __init__(self, graph, stats_manager, name="DFS"):
        super().__init__(name, graph, stats_manager)

    def suggest_next(self, start, goal):
        """
        Suggests the next node to move towards from start to goal using DFS.
        """
        self.reset()
        came_from = {start: None}
        self.visited.add(start)

        # DFS stack
        stack = [start]

        while stack:
            current = stack.pop()

            if current == goal:
                break

            for neighbor, cost in self.graph.neighbors(current):
                # Skip blocked edges or blocked nodes dynamically
                if cost == float('inf'):
                    continue
                if neighbor in self.visited:
                    continue
                came_from[neighbor] = current
                stack.append(neighbor)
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

        # Return the next node
        next_node = path[1] if len(path) > 1 else goal
        return next_node

