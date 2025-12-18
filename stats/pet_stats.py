class PetStats:
    def __init__(self, name, mode):
        self.name = name
        self.mode = mode

        self.games_used = 0
        self.games_won = 0
        self.games_lost = 0

        self.best_time = float("inf")

    @property
    def accuracy(self):
        if self.games_used == 0:
            return 0.0
        return (self.games_won / self.games_used) * 100
