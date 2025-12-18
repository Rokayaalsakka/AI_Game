import os
from persistence.save_load import save, load
from stats.player_stats import PlayerMapStats
from stats.pet_stats import PetStats

STATS_FILE = "stats.json"

class StatsManager:
    def __init__(self):
        self.player_stats = {}   # map_id → PlayerMapStats
        self.pet_stats = {}      # pet_name → PetStats

        self.load_stats()

    def load_stats(self):
        data = load(STATS_FILE)

        # ----- Load player stats (per map) -----
        for map_id, p_data in data.get("player_stats", {}).items():
            p = PlayerMapStats(map_id)
            p.games_played = p_data["games_played"]
            p.games_won = p_data["games_won"]
            p.games_lost = p_data["games_lost"]
            p.best_time = p_data["best_time"]
            p.best_pet = p_data["best_pet"]
            self.player_stats[map_id] = p

        # ----- Load pet stats (global per pet) -----
        for pet_name, ps_data in data.get("pet_stats", {}).items():
            ps = PetStats(pet_name)
            ps.games_used = ps_data["games_used"]
            ps.games_won = ps_data["games_won"]
            ps.games_lost = ps_data["games_lost"]
            ps.best_time = ps_data["best_time"]
            ps.wrong_decisions = ps_data["wrong_decisions"]
            ps.total_decisions = ps_data["total_decisions"]
            ps.max_memory_used = ps_data["max_memory_used"]
            self.pet_stats[pet_name] = ps

    def save_stats(self):
        data = {
            "player_stats": {},
            "pet_stats": {}
        }

        # Save player stats
        for map_id, p in self.player_stats.items():
            data["player_stats"][map_id] = {
                "games_played": p.games_played,
                "games_won": p.games_won,
                "games_lost": p.games_lost,
                "best_time": p.best_time,
                "best_pet": p.best_pet
            }

        # Save global pet stats
        for pet_name, ps in self.pet_stats.items():
            data["pet_stats"][pet_name] = {
                "games_used": ps.games_used,
                "games_won": ps.games_won,
                "games_lost": ps.games_lost,
                "best_time": ps.best_time,
                "wrong_decisions": ps.wrong_decisions,
                "total_decisions": ps.total_decisions,
                "max_memory_used": ps.max_memory_used
            }

        save(data, STATS_FILE)

    # -------------------------------------------------
    # ACCESSORS
    # -------------------------------------------------
    def get_player_stats(self, map_id):
        if map_id not in self.player_stats:
            self.player_stats[map_id] = PlayerMapStats(map_id)
        return self.player_stats[map_id]

    def get_pet_stats(self, pet_name):
        if pet_name not in self.pet_stats:
            self.pet_stats[pet_name] = PetStats(pet_name)
        return self.pet_stats[pet_name]

    # -------------------------------------------------
    # UPDATE AFTER A GAME RUN
    # -------------------------------------------------
    def update_after_game(self, map_id, pet_name, won, time_taken, wrong_decisions, total_decisions, memory_used):
        
        # ----- Update player stats (per map) -----
        p = self.get_player_stats(map_id)
        p.games_played += 1

        if won:
            p.games_won += 1
        else:
            p.games_lost += 1

        if won and time_taken < p.best_time:
            p.best_time = time_taken
            p.best_pet = pet_name

        # ----- Update GLOBAL pet stats -----
        ps = self.get_pet_stats(pet_name)
        ps.games_used += 1

        if won:
            ps.games_won += 1
        else:
            ps.games_lost += 1

        if won and time_taken < ps.best_time:
            ps.best_time = time_taken

        ps.wrong_decisions += wrong_decisions
        ps.total_decisions += total_decisions

        ps.max_memory_used = max(ps.max_memory_used, memory_used)

        # Save
        self.save_stats()
