import heapq
from pets.base_pet import BasePet

class UCSPet(BasePet):
    def __init__(self, graph, stats_manager, name="UCS"):
        super().__init__(name, graph, stats_manager)

    def suggest_next(self, start, goal):
        """
        Suggests the next node to move towards from start to goal using UCS.
        """
        self.reset()
        frontier = [(0, start)]  # Priority queue: (cost, node)
        came_from = {start: None}
        cost_so_far = {start: 0}

        while frontier:
            current_cost, current = heapq.heappop(frontier)

            if current == goal:
                break

            for neighbor, weight in self.graph.neighbors(current):
                # Skip blocked edges or blocked nodes
                if weight == float('inf') or len(self.graph.neighbors(neighbor)) == 0:
                    continue

                new_cost = current_cost + weight
                if neighbor not in cost_so_far or new_cost < cost_so_far[neighbor]:
                    cost_so_far[neighbor] = new_cost
                    heapq.heappush(frontier, (new_cost, neighbor))
                    came_from[neighbor] = current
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
