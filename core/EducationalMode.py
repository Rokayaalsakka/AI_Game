# educational_mode.py
import time
import random

from pets.PetRecommendations import PetRecommendations
from .input_handler import InputHandler

# Import all pet algorithms
from pets.bfs import BFSPet
from pets.dfs import DFSPet
from pets.ucs import UCSPet
from pets.Astar import AStarPet
from pets.greedy import GreedyPet
from pets.IDA import IDAStarPet

class EducationalMode:
    def __init__(self, graph, player_start, goal, obstacle_manager=None):
        self.graph = graph
        self.player_pos = player_start
        self.goal = goal
        self.obstacle_manager = obstacle_manager
        self.input_handler = InputHandler()
        self.pet = self.choose_algorithm()

    # --- Choose which algorithm/pet to use ---
    def choose_algorithm(self):
        print("Choose your algorithm/pet:")
        print("1. BFS")
        print("2. DFS")
        print("3. UCS")
        print("4. A*")
        print("5. Greedy")
        print("6. IDA*")
        
        choice = input("Enter number (1-6): ").strip()
        stats_manager = None  # replace if you have a stats manager

        if choice == "1":
            return BFSPet(self.graph, stats_manager)
        elif choice == "2":
            return DFSPet(self.graph, stats_manager)
        elif choice == "3":
            return UCSPet(self.graph, stats_manager)
        elif choice == "4":
            return AStarPet(self.graph, stats_manager, self.goal)
        elif choice == "5":
            return GreedyPet(self.graph, stats_manager, self.goal)
        elif choice == "6":
            return IDAStarPet(self.graph, stats_manager, self.goal)
        else:
            print("Invalid choice. Please choose a number between 1 and 6.")
            return None


    # --- Main game loop ---
    def play(self):
        print(f"\n🎮 Starting Educational Mode! Goal: {self.goal}\n")

        while self.player_pos != self.goal:
            # --- 1. Pet recommendation ---
            recommendation = PetRecommendations.next_step_recommendation(
                self.pet, self.graph, self.player_pos, self.goal
            )
            print(f"Recommendation: {recommendation}")

            # --- 2. Obstacles ---
            if self.obstacle_manager:
                if random.random() < 0.3:  # 30% chance to spawn
                    self.obstacle_manager.spawn_random()
                for obs in self.obstacle_manager.active:
                    if self.player_pos in obs.affected_nodes():
                        alert = PetRecommendations.obstacle_alert(
                            self.player_pos, obs.type
                        )
                        print(f"Obstacle alert: {alert}")

            # --- 3. Show available moves ---
            neighbors = self.graph.neighbors(self.player_pos)
            if not neighbors:
                print("No moves available! You're stuck!")
                break

            direction_map = {}
            print("Available moves:")
            for n, _ in neighbors:
                dir_text = PetRecommendations.get_direction(self.graph, self.player_pos, n).upper()
                direction_map[dir_text] = n
                print(f"  {dir_text} -> {n}")

            # --- 4. Get player input ---
            commands = self.input_handler.process_input()
            if not commands:
                continue

            action = commands[0]
            if action == "QUIT":
                print("Game exited.")
                break
            elif action in direction_map:
                self.player_pos = direction_map[action]
                print(f"You moved {action} to {self.player_pos}.\n")
            else:
                print(f"Invalid move! Choose from: {list(direction_map.keys())}\n")
                continue

            time.sleep(0.2)

        if self.player_pos == self.goal:
            print("🏆 Congratulations! You reached the goal!")
