import sys
import os

# Make sure root folder is on path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from Gui.loginScreen import login_screen
from Gui.ModesScreen import modes_screen
from Gui.MapScreen import map_select_screen
from Gui.gameScreen import start_game


def main():
    # ---------- 1. LOGIN ----------
    username = login_screen()
    if not username:
        print("Login cancelled.")
        return

    print(f"Logged in as: {username}")

    # ---------- 2. MODE SELECTION ----------
    mode = modes_screen()
    if not mode:
        print("Mode selection cancelled.")
        return

    print(f"Selected mode: {mode}")

    # ---------- 3. MAP SELECTION ----------
    map_file = map_select_screen(mode)
    if not map_file:
        print("Map selection cancelled.")
        return

    print(f"Selected map file: {map_file}")

    # ---------- 4. START GAME ----------
    start_game(
        username=username,
        map_file=map_file,
        mode=mode
    )


if __name__ == "__main__":
    main()
