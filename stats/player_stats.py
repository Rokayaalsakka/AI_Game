class PlayerMapStats:
    def __init__(self, map_id, mode):
        self.map_id = map_id
        self.mode = mode

        self.games_played = 0
        self.games_won = 0
        self.games_lost = 0

        self.best_time = float("inf")
        self.best_opponent = None
