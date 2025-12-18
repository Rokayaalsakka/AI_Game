from stats.player_stats import PlayerMapStats
from stats.pet_stats import PetStats
from persistence.user_manager import stats_path, load_user_stats, save_user_stats

class StatsManager:
    def __init__(self, username):
        self.username = username
        self.file_path = stats_path(username)
        data = load_user_stats(username)
        self.player_stats = data.get("player_stats", {})
        self.pet_stats = data.get("pet_stats", {})
        self.killer_stats = data.get("killer_stats", {"wins": 0, "losses": 0})

    def save_all(self):
        data = {
            "player_stats": self.player_stats,
            "pet_stats": self.pet_stats,
            "killer_stats": self.killer_stats
        }
        save_user_stats(self.username, data)

    def get_player_stats(self, map_id, mode):
        key = f"{map_id}|{mode}"
        if key not in self.player_stats:
            self.player_stats[key] = {
                "games_played": 0,
                "games_won": 0,
                "games_lost": 0,
                "best_time": None,
                "best_opponent": None
            }
        return self.player_stats[key]

    def get_pet_stats(self, pet_name, mode):
        key = f"{pet_name}|{mode}"
        if key not in self.pet_stats:
            self.pet_stats[key] = {
                "games_used": 0,
                "games_won": 0,
                "games_lost": 0,
                "best_time": None
            }
        return self.pet_stats[key]

    def update_after_game(self, map_id, mode, pet_name, player_won, time_taken):
        p = self.get_player_stats(map_id, mode)
        p["games_played"] += 1
        if player_won:
            p["games_won"] += 1
        else:
            p["games_lost"] += 1
        if player_won and (p["best_time"] is None or time_taken < p["best_time"]):
            p["best_time"] = time_taken
            p["best_opponent"] = pet_name
        self.player_stats[f"{map_id}|{mode}"] = p
        ps = self.get_pet_stats(pet_name, mode)
        ps["games_used"] += 1
        if player_won:
            ps["games_lost"] += 1
        else:
            ps["games_won"] += 1
        if ps["best_time"] is None or time_taken < ps["best_time"]:
            ps["best_time"] = time_taken
        self.pet_stats[f"{pet_name}|{mode}"] = ps
        self.save_all()

    def update_killer_stats(self, won: bool):
        if won:
            self.killer_stats["wins"] += 1
        else:
            self.killer_stats["losses"] += 1
        self.save_all()