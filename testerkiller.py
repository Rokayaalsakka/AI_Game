import sys
import os

# 1. Ensure the system can find the other modules (graphs, stats, Killer)
# We add the parent directory to sys.path
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PARENT_DIR = os.path.dirname(SCRIPT_DIR)
if PARENT_DIR not in sys.path:
    sys.path.append(PARENT_DIR)

# 2. Import your fixed function
try:
    from killerGame import start_killer_mode
except ImportError:
    # If the file is named differently or in a subfolder
    from Gui.killerGame import start_killer_mode

def main():
    print("--- Starting Killer Mode Test ---")
    
    # Configuration
    # Ensure "KillerMap1.json" (or your graph file) exists in your project root
    test_username = "Player1"
    test_map_json = "Utilities/KillerMap1.json" 
    
    try:
        start_killer_mode(
            username=test_username,
            map_file=test_map_json,
            ai_depth=3
        )
    except Exception as e:
        print(f"Game crashed with error: {e}")

if __name__ == "__main__":
    main()