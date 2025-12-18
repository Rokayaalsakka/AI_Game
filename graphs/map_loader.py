import json
from graphs.graph import Graph

def load_map(path):
    with open(path, "r") as file:
        data = json.load(file)

    graph = Graph()

    # Add nodes WITH positions
    for node_id, pos in data["nodes"].items():
        graph.add_node(node_id, pos["x"], pos["y"])

    # Add edges
    for from_node, to_node, cost in data["edges"]:
        graph.add_edge(from_node, to_node, cost)

    start = data["start"]
    goal = data["goal"]
    grid = data.get("grid", None)

    return graph, start, goal, grid
