import sys

class InputHandler:
    def __init__(self):
        self.command_map = {
            "w": "UP",
            "up": "UP",
            "8": "UP",
            
            "s": "DOWN",
            "down": "DOWN",
            "2": "DOWN",
            
            "a": "LEFT",
            "left": "LEFT",
            "4": "LEFT",
            
            "d": "RIGHT",
            "right": "RIGHT",
            "6": "RIGHT",
            
            "enter": "SELECT",
            "go": "SELECT",
            " ": "SELECT",
            
            "q": "QUIT",
            "quit": "QUIT",
            "exit": "QUIT"
        }

    def process_input(self):

        try:
            user_input = input("Enter command (w/a/s/d to move, q to quit): ").strip().lower()
            
            action = self.command_map.get(user_input)
            
            if action:
                return [action]
            else:
                print(f"Unknown command: {user_input}")
                return []
                
        except (KeyboardInterrupt, EOFError):
            return ["QUIT"]