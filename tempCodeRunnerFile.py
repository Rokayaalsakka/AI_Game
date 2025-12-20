from Gui.killerGame import start_killer_mode
from Gui.MapScreen import map_select_screen

if __name__ == "__main__":
   start_killer_mode(
    username="Player1",
    map_file="maps/map1.json",
    mode="killer",
    ai_depth=3
)