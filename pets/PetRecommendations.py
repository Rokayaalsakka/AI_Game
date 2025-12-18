# PetRecommendations.py
class PetRecommendations:
    @staticmethod
    def get_direction(graph, current, next_node):
        x1, y1 = graph.get_position(current)
        x2, y2 = graph.get_position(next_node)

        if x2 > x1:
            return "right"
        elif x2 < x1:
            return "left"
        elif y2 > y1:
            return "down"
        elif y2 < y1:
            return "up"
        else:
            return "here"  # same spot (rare)

    @staticmethod
    def next_step_recommendation(pet, graph, current, goal):
        next_node = pet.suggest_next(current, goal)
        if not next_node:
            return pet.last_message
        direction = PetRecommendations.get_direction(graph, current, next_node)
        return f"Move {direction} towards {next_node}!"

    @staticmethod
    def obstacle_alert(node, obstacle_type):
        alerts = {
            "bees": f"Watch out! Bees near {node}! 🐝",
            "dog": f"Uh-oh! Dog blocking {node}! 🐶",
            "construction": f"Careful! Construction at {node}! 🚧"
        }
        return alerts.get(obstacle_type, f"Something is blocking {node}!")
