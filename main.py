from Gui.loginScreen import login_screen
from Gui.ModesScreen import modes_screen
from Gui.MapScreen import map_select_screen
from Gui.PlayerScreen1 import player_screen
from Gui.gameScreen import start_game
from Gui.killerGame2 import start_killer_mode
from Gui.RaceModeScreen import start_race_mode
from Gui.player_select_screen import player_select_screen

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

        # ---------- 4. START GAME OR PLAYER SCREEN ----------
        if mode == "killer":

            while True:  # 🔁 KILLER RESTART LOOP
                player_id = player_select_screen(username,map_file,mode="killer")
                if player_id is None:
                    return

                result = start_killer_mode(
                    username=username,
                    map_file=map_file,
                    mode=mode,
                    ai_depth=3,
                    player_id=player_id
                )

                if result == "restart":
                    continue          # 🔁 stays INSIDE killer loop

                if result == "modes":
                    break             # ⬅ exit killer loop → modes

                return                # exit app

        elif mode == "race":
            pet_name = player_screen(username, map_file, mode)
            if pet_name == "BACK":
                continue
            
            start_race_mode(
                username=username,
                map_file=map_file,
                mode=mode,
                pet_name=pet_name
            )

        elif mode == "educational":
            # Normal mode → show PlayerScreen1
            pet_name = player_screen(username, map_file, mode)
            if pet_name == "BACK":
                continue  # go back to map selection

            # Start normal game
            result = start_game(
                username=username,
                map_file=map_file,
                mode=mode,
                pet_name=pet_name
            )

            if result == "EXIT":
                return  # exit the entire program
            elif result == "MAIN_MENU":
                continue  # go back to mode selection

if __name__ == "__main__":
    main()
