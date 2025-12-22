import sys
import os

# Make sure root folder is on path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from Gui.loginScreen import login_screen
from Gui.ModesScreen import modes_screen
from Gui.MapScreen import map_select_screen
from Gui.gameScreen import start_game
from Gui.PetsScreen import pet_selection_window
from Gui.killerGame import start_killer_mode

def main():
    # ---------- 1. LOGIN ----------
    username = login_screen()
    if not username:
        print("Login cancelled.")
        return

    print(f"Logged in as: {username}")

    while True:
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
            continue

        print(f"Selected map file: {map_file}")

        # ---------- 4. PET SELECTION ----------
        pet_name = None
        if mode != "killer":
            pet_name = pet_selection_window(username, mode)
            if not pet_name:
                print("Pet selection cancelled.")
                continue

        print(f"Selected pet: {pet_name}")

        # ---------- 5. START GAME ----------
        if mode == "killer":
            result = start_killer_mode(
                username=username,
                map_file=map_file,
                mode=mode,
                ai_depth=3
            )

            if result == "restart":
                continue

            if result == "modes":
                continue

            return

        else:
            start_game(
                username=username,
                map_file=map_file,
                mode=mode,
                pet_name=pet_name
            )

if __name__ == "__main__":
    main()
