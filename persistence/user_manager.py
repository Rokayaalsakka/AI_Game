import json
import os
import linecache

USERS_DIR = "persistence/users"

def ensure_users_dir():
    os.makedirs(USERS_DIR, exist_ok=True)

def player_stats_path(username):
    return f"{USERS_DIR}/{username}_playerstats.json"

def pet_stats_path(username):
    return f"{USERS_DIR}/{username}_petstats.json"

def game_stats_path(username):
    return f"{USERS_DIR}/{username}_gamestats.json"

def username_path(username):
    return f"{USERS_DIR}/{username}_info.json"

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
    ensure_users_dir()
    return os.path.exists(player_stats_path(username))

def signup_user(username,password):
    ensure_users_dir()
    if user_exists(username):
        return False
    user_info = {"password": password}
    
    with open(username_path(username), "w") as f:
        json.dump(user_info, f, indent=4)

    with open(player_stats_path(username), "w") as f:
        json.dump(initial_player_stats(), f, indent=4)

    with open(pet_stats_path(username), "w") as f:
        json.dump(initial_pet_stats(), f, indent=4)

    with open(game_stats_path(username), "w") as f:
        json.dump(initial_game_state(), f, indent=4)

    return True

def login_user(username, password):
    if not user_exists(username):
        return False
    with open(username_path(username), "r") as f:
        stored_password = json.load(f)
    return stored_password == password
