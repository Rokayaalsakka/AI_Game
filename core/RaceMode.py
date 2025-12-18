import time
import os
from pets.PetRecommendations import PetRecommendations
from .input_handler import InputHandler

# Import all pet algorithms
from pets.bfs import BFSPet
from pets.dfs import DFSPet
from pets.ucs import UCSPet
from pets.Astar import AStarPet
from pets.greedy import GreedyPet
from pets.IDA import IDAStarPet

class RaceMode:

    def __init__(self, graph, start_pos, goal):
        self.graph = graph
        self.goal = goal
        
        # Positions
        self.player_pos = start_pos
        self.bot_pos = start_pos
        
        self.input_handler = InputHandler()
        
        # Game Settings
        self.turn_count = 0
        self.bot_move_delay = 2  # Bot moves every 2nd player move
        self.start_time = None

        
        self.pet_name, self.bot = self.choose_opponent()

    def choose_opponent(self):
        os.system('cls' if os.name == 'nt' else 'clear')
        print("=== SELECT YOUR OPPONENT ===")
        print("1. BFS Bot    (Difficulty: Hard - Optimal)")
        print("2. DFS Bot    (Difficulty: Easy - Erratic)")
        print("3. UCS Bot    (Difficulty: Medium - Cost Aware)")
        print("4. A* Bot     (Difficulty: Expert - Smartest)")
        print("5. Greedy Bot (Difficulty: Easy - Short Sighted)")
        print("6. IDA* Bot   (Difficulty: Hard - Deep Thinker)")
        
        choice = input("\nChoose a bot to race against (1-6): ").strip()
        
        if choice == "1": return "BFS-Bot", BFSPet(self.graph, None)
        elif choice == "2": return "DFS-Bot", DFSPet(self.graph, None)
        elif choice == "3": return "UCS-Bot", UCSPet(self.graph, None)
        elif choice == "4": return "A*-Bot", AStarPet(self.graph, None, self.goal)
        elif choice == "5": return "Greedy-Bot", GreedyPet(self.graph, None, self.goal)
        elif choice == "6": return "IDA*-Bot", IDAStarPet(self.graph, None, self.goal)
        else:
            print("Unknown challenger. Face the BFS-Bot!")
            return "BFS-Bot", BFSPet(self.graph, None)

    def display_status(self):
        print("-" * 40)
        print(f"🏁 GOAL: {self.goal}")
        print(f"👤 PLAYER: {self.player_pos}")
        print(f" {self.pet_name}: {self.bot_pos}")
        print("-" * 40)

    def play(self):
        self.start_time = time.time()
        print(f"\n RACE START! Beat the {self.pet_name} to the finish!")

        while True:
            self.display_status()
            
            # --- PLAYER PHASE ---
            neighbors = self.graph.neighbors(self.player_pos)
            direction_map = {
                PetRecommendations.get_direction(self.graph, self.player_pos, n).upper(): n 
                for n, _ in neighbors
            }
            
            print(f"Possible moves: {list(direction_map.keys())}")
            commands = self.input_handler.process_input()
            
            if not commands: continue
            action = commands[0]

            if action == "QUIT":
                print("You forfeited the race!")
                break
            
            if action in direction_map:
                self.player_pos = direction_map[action]
                self.turn_count += 1
            else:
                print("Invalid move! You stumbled!")
                self.turn_count += 1 

            # Check win condition
            if self.player_pos == self.goal:
                total_time = time.time() - self.start_time
                print("\n🏆 VICTORY! You reached the goal first!")
                print(f"Time: {total_time:.2f}s | Moves: {self.turn_count}")
                break

            # --- BOT PHASE ---
            # The bot only moves every X turns
            if self.turn_count % self.bot_move_delay == 0:
                print(f"\n {self.pet_name} is thinking...")
                time.sleep(0.5) # Dramatic pause
                
                # Use the pet's algorithm to find its next move
                # We pass bot_pos as the 'start' so it calculates from its current spot
                bot_suggestion = self.bot.suggest_next(self.bot_pos, self.goal)
                
                if bot_suggestion:
                    self.bot_pos = bot_suggestion
                    print(f" {self.pet_name} moved to {self.bot_pos}!")
                else:
                    print(f" {self.pet_name} is stuck!")

            # Check Loss Condition
            if self.bot_pos == self.goal:
                print(f"\n DEFEAT! The {self.pet_name} reached the goal first.")
                break