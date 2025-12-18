class BasePet:
    def __init__(self, name, graph, stats_manager):
        self.name = name
        self.graph = graph
        self.stats_manager = stats_manager
        self.visited = set()
        self.path = []
        self.last_message=""
        self.prev_neighbours={}

    def reset(self):
        self.visited.clear()
        self.path = []
        self.last_message=""
        
    def explain(self):
        return self.last_message











