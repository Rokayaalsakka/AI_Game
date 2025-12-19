import os
import json

USERS_DIR = "persistence/users"

# ---------------- PATH HELPERS ----------------
def get_user_folder(username):
    return os.path.join(USERS_DIR, username)

def ensure_user_setup(username):
    os.makedirs(get_user_folder(username), exist_ok=True)
    return get_user_folder(username)

def username_path(username):
    return os.path.join(get_user_folder(username), "info.json")

def stats_path(username):
    """Unified stats file for each user"""
    return os.path.join(get_user_folder(username), "stats.json")

# ---------------- INITIAL STATS ----------------
def initial_player_stats():
    return {}

def initial_pet_stats():
    return {}

def initial_killer_stats():
    return {"wins": 0, "losses": 0}

def initial_stats():
    """Return full initial stats structure"""
    return {
        "player_stats": initial_player_stats(),
        "pet_stats": initial_pet_stats(),
        "killer_stats": initial_killer_stats()
    }

# ---------------- USER CHECKS ----------------
def user_exists(username):
    return os.path.exists(get_user_folder(username))

# ---------------- LOAD / SAVE ----------------
def load_user_stats(username):
    ensure_user_setup(username)
    path = stats_path(username)
    if not os.path.exists(path):
        return initial_stats()
    try:
        with open(path, "r") as f:
            return json.load(f)
    except json.JSONDecodeError:
        return initial_stats()

def save_user_stats(username, data):
    ensure_user_setup(username)
    with open(stats_path(username), "w") as f:
        json.dump(data, f, indent=4)

# ---------------- SIGNUP / LOGIN ----------------
def signup_user(username, password):
    username = username.strip()
    if not username or not password or user_exists(username):
        return False
    try:
        ensure_user_setup(username)
        # Save password
        with open(username_path(username), "w") as f:
            json.dump(password, f)
        # Save initial stats
        save_user_stats(username, initial_stats())
        return True
    except Exception as e:
        print(f"Signup error: {e}")
        return False

def login_user(username, password):
    username = username.strip()
    if not username or not user_exists(username):
        return False
    try:
        with open(username_path(username), "r") as f:
            stored_password = json.load(f)
        return stored_password == password
    except (FileNotFoundError, json.JSONDecodeError):
        return False
