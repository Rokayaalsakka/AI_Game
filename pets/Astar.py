import heapq
import math
from pets.base_pet import BasePet

class AStarPet(BasePet):
    def __init__(self, graph, stats_manager, goal):
        super().__init__("A*", graph, stats_manager)
        self.goal = goal  # store goal

    def heuristic(self, node):
        # Euclidean distance based on x,y positions
        x1, y1 = self.graph.get_position(node)
        x2, y2 = self.graph.get_position(self.goal)
        return math.sqrt((x1 - x2)**2 + (y1 - y2)**2)

    def suggest_next(self, start, goal):
        self.reset()
        self.goal = goal  # update goal dynamically

        frontier = []
        heapq.heappush(frontier, (0, start))

        came_from = {start: None}
        cost_so_far = {start: 0}

        while frontier:
            _, current = heapq.heappop(frontier)

            if current == goal:
                break

            for neighbor, cost in self.graph.neighbors(current):
                if cost == math.inf:
                    continue  # skip blocked edges

                new_cost = cost_so_far[current] + cost
                if neighbor not in cost_so_far or new_cost < cost_so_far[neighbor]:
                    cost_so_far[neighbor] = new_cost
                    priority = new_cost + self.heuristic(neighbor)
                    heapq.heappush(frontier, (priority, neighbor))
                    came_from[neighbor] = current
                    self.visited.add(neighbor)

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

        next_node = path[1]
        total_cost = cost_so_far[goal]

        self.last_message = (
            f"From {start}, go to {next_node}. "
            f"Total path cost to {goal}: {total_cost:.1f}."
        )

        return next_node
