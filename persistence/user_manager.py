import os
import json

USERS_DIR = "persistence/users"

def get_user_folder(username):
    """Returns the path to the specific player's folder."""
    return os.path.join(USERS_DIR, username)

def ensure_user_setup(username):
    """Creates the persistence/users folder and the player's specific sub-folder."""
    user_path = get_user_folder(username)
    os.makedirs(user_path, exist_ok=True)
    return user_path

def username_path(username):
    return os.path.join(get_user_folder(username), "info.json")

def player_stats_path(username):
    return os.path.join(get_user_folder(username), "playerstats.json")

def pet_stats_path(username):
    return os.path.join(get_user_folder(username), "petstats.json")

def game_stats_path(username):
    return os.path.join(get_user_folder(username), "gamestats.json")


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
