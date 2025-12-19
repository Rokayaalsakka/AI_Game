import os
import json

USERS_DIR = "persistence/users"

def get_user_folder(username):
    return os.path.join(USERS_DIR, username)

def ensure_user_setup(username):
    os.makedirs(get_user_folder(username), exist_ok=True)
    return get_user_folder(username)

def username_path(username):
    return os.path.join(get_user_folder(username), "info.json")

# New structure
def player_stats_path(username):
    return os.path.join(get_user_folder(username), "playerstats.json")

def pet_stats_path(username):
    return os.path.join(get_user_folder(username), "petstats.json")

def game_stats_path(username):
    return os.path.join(get_user_folder(username), "gamestats.json")

# Compatibility for old StatsManager
def stats_path(username):
    """Return path to player stats (old StatsManager expects single file)"""
    return player_stats_path(username)

def load_user_stats(username):
    """Load player stats (old StatsManager expects all stats here)"""
    if not os.path.exists(player_stats_path(username)):
        return {
            "player_stats": {},
            "pet_stats": {},
            "killer_stats": {"wins":0,"losses":0}
        }
    # Merge the three files into the old format
    data = {}
    # Player stats
    try:
        with open(player_stats_path(username), "r") as f:
            data["player_stats"] = json.load(f)
    except:
        data["player_stats"] = {}
    # Pet stats
    try:
        with open(pet_stats_path(username), "r") as f:
            data["pet_stats"] = json.load(f)
    except:
        data["pet_stats"] = {}
    # Killer / game stats
    try:
        with open(game_stats_path(username), "r") as f:
            data["killer_stats"] = json.load(f)
    except:
        data["killer_stats"] = {"wins":0,"losses":0}
    return data

def save_user_stats(username, data):
    """Save player, pet, and killer stats separately"""
    ensure_user_setup(username)
    # Player stats
    with open(player_stats_path(username), "w") as f:
        json.dump(data.get("player_stats", {}), f, indent=4)
    # Pet stats
    with open(pet_stats_path(username), "w") as f:
        json.dump(data.get("pet_stats", {}), f, indent=4)
    # Killer stats
    with open(game_stats_path(username), "w") as f:
        json.dump(data.get("killer_stats", {}), f, indent=4)
def initial_player_stats():
    return {
        "games_won": 0,
        "games_lost": 0,
        "shortest_time": None,
        "shortest_time_with_pet": None
    }

def initial_pet_stats():
    return {
        "games_won": 0,
        "games_lost": 0,
        "shortest_time": None,
        "accuracy": 0.0
    }

def initial_game_state():
    return {
        "current_position": None,
        "goal": None,
        "map": None,
        "pet": None,
        "obstacles": {},
        "games_played": []
    }
    
def user_exists(username):
    # Check if the folder for this user already exists
    return os.path.exists(get_user_folder(username))

def signup_user(username, password):
    # Strip whitespace and check if empty
    username = username.strip()
    if not username or not password: 
        return False
        
    if user_exists(username):
        return False
    
    try:
        # 1. Create the specific folder for the player
        ensure_user_setup(username)

        # 2. Save the files inside that new folder
        with open(username_path(username), "w") as f:
            json.dump(password, f)
            
        with open(player_stats_path(username), "w") as f:
            json.dump(initial_player_stats(), f)

        with open(pet_stats_path(username), "w") as f:
            json.dump(initial_pet_stats(), f, indent=4)

        with open(game_stats_path(username), "w") as f:
            json.dump(initial_game_state(), f, indent=4)
        return True
    except Exception as e:
        print(f"Signup error: {e}")
        return False

def login_user(username, password):
    username = username.strip()
    # If username is empty or doesn't exist, stop immediately
    if not username or not user_exists(username):
        return False
    
    try:
        with open(username_path(username), "r") as f:
            stored_password = json.load(f)
        return stored_password == password
    except (FileNotFoundError, json.JSONDecodeError):
        # If the file is missing or corrupted, treat as wrong details
        return False