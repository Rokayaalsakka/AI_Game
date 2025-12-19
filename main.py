import sys
import os

# Make sure root folder is on path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from Gui.loginScreen import login_screen
from Gui.gameScreen import start_game


def main():
    username = login_screen()

    if username:
        print(f"Logged in as: {username}")
        start_game(username)
    else:
        print("Login failed or window closed.")


if __name__ == "__main__":
    main()
