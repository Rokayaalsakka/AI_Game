import random
import os
from graphs.map_loader import load_map
from core.EducationalMode import EducationalMode
from core.RaceMode import RaceMode
from Obstacles.obstacle_manager import ObstacleManager
from Killer.KillerMode import adversarial_game_loop


def main():
    graph, start_node, goal_node, _ = load_map("maps/map1.json")

    while True:
        os.system("cls" if os.name == "nt" else "clear")

        print("==============================")
        print("      GAME MODE SELECTOR      ")
        print("==============================")
        print("1. Educational Mode (Obstacles)")
        print("2. Killer Mode (Adversarial AI)")
        print("3. Race Mode (Beat the path)")
        print("4. Exit Game")
        print("------------------------------")
        choice = input("Select a mode (1-4): ").strip()

        if choice == "1":
            print("\nStarting Educational Mode...")
            obstacle_manager = ObstacleManager(
                graph, goal_node=goal_node, safe_radius=1.0
            )
            edu_mode = EducationalMode(graph, start_node, goal_node, obstacle_manager)
            edu_mode.play()
            input("\nMode finished. Press Enter to return to menu...")

        elif choice == "2":
            print("\nStarting Killer Mode...")
            all_nodes = list(graph.adjacency_list.keys())
            start_neighbors = [n for n, _ in graph.neighbors(start_node)]
            forbidden = {start_node, "C", goal_node}.union(set(start_neighbors))
            possible_enemy_starts = [n for n in all_nodes if n not in forbidden]

            if not possible_enemy_starts:
                possible_enemy_starts = [
                    n for n in all_nodes if n != start_node and n != goal_node
                ]

            enemy_start = random.choice(possible_enemy_starts)

            adversarial_game_loop(graph, start_node, enemy_start, goal_node)
            input("\nMode finished. Press Enter to return to menu...")

        elif choice == "3":
            print("\nStarting Race Mode...")
            race_mode = RaceMode(graph, start_node, goal_node)
            race_mode.play()
            input("\nMode finished. Press Enter to return to menu...")

        elif choice == "4":
            print("Thanks for playing! Goodbye.")
            break

        else:
            print("Invalid selection. Please try again.")
            input("Press Enter to continue...")


if __name__ == "__main__":
    main()