from persistence.user_manager import load_user_stats, save_user_stats


class StatsManager:
    def __init__(self, username: str):
        self.username = username
        
        data = load_user_stats(username)

        self.player_stats = data.get("player_stats", {})
        self.pet_stats = data.get("pet_stats", {})
        self.killer_stats = data.get("killer_stats", {
            "wins": 0,
            "losses": 0
        })

    # ---------------- SAVE ----------------
    def save_all(self):
        save_user_stats(self.username, {
            "player_stats": self.player_stats,
            "pet_stats": self.pet_stats,
            "killer_stats": self.killer_stats
        })

    # ---------------- PLAYER STATS ----------------
    def get_player_stats(self, map_id: str, mode: str):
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

    # ---------------- PET STATS ----------------
    def get_pet_stats(self, pet_name: str, mode: str):
        key = f"{pet_name}|{mode}"

        if key not in self.pet_stats:
            self.pet_stats[key] = {
                "games_used": 0,
                "games_won": 0,
                "games_lost": 0,
                "best_time": None
            }

        return self.pet_stats[key]
    def get_killer_stats(self):
        return self.killer_stats
    # ---------------- GAME UPDATE ----------------
    def update_after_game(
        self,
        map_id: str,
        mode: str,
        pet_name: str,
        player_won: bool,
        time_taken: float
    ):
        # ---- PLAYER ----
        p = self.get_player_stats(map_id, mode)
        p["games_played"] += 1
        if player_won:
            p["games_won"] += 1
        else:
            p["games_lost"] += 1

        if player_won and (p["best_time"] is None or time_taken < p["best_time"]):
            p["best_time"] = time_taken
            p["best_opponent"] = pet_name

        # ---- PET (ONLY FOR RACE MODE) ----
        if mode == "race":
            ps = self.get_pet_stats(pet_name, mode)
            ps["games_used"] += 1
            if player_won:
                ps["games_lost"] += 1
            else:
                ps["games_won"] += 1

            if ps["best_time"] is None or time_taken < ps["best_time"]:
                ps["best_time"] = time_taken

        self.save_all()

    # ---------------- KILLER MODE ----------------
    def update_killer_stats(self, won: bool):
        if won:
            self.killer_stats["wins"] += 1
        else:
            self.killer_stats["losses"] += 1

        self.save_all()
        print("AFTER:", self.killer_stats)


    # ---------------- DERIVED STATS ----------------
    def get_pet_accuracy(self, pet_name: str, mode: str) -> float:
        ps = self.get_pet_stats(pet_name, mode)
        if ps["games_used"] == 0:
            return 0.0
        return (ps["games_won"] / ps["games_used"]) * 100
