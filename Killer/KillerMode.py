
import os
import random
from Killer.enemy import EnemyAI

def clear_console():
    os.system('cls' if os.name == 'nt' else 'clear')

def display_status(player, enemy, goal, graph):
    print("\n--- Current Game State ---")
    for node in graph.adjacency_list.keys():
        pos = graph.get_position(node) 
        label = f"Node {node} {pos}"
        if node == player: label += " [PLAYER]"
        if node == enemy:  label += " [ENEMY]"
        if node == goal:   label += " [GOAL]"
        print(label)
    print("-" * 25)

def adversarial_game_loop(graph, start, enemy_start, goal):
    player = start
    enemy = enemy_start
    ai = EnemyAI(graph, depth=3)

    while True:
        clear_console()
        display_status(player, enemy, goal, graph)

        if player == goal:
            print("Victory! You reached the goal. 🎉")
            break
        if player == enemy:
            print("Game Over! The killer caught you. 💀")
            break

        valid_moves = [n for n, _ in graph.neighbors(player)]
        enemy_moves = [n for n, _ in graph.neighbors(enemy)]
        print(f"Your Position: {player}")
        print(f"Possible Moves: {valid_moves}")
        print(f"Enemy's Possible Moves: {enemy_moves}")

        move = ""
        while move not in valid_moves:
            move = input("Enter your next node: ").strip().upper()
            if move not in valid_moves:
                print("Invalid move. Please choose a connected node.")

        player = move
        
        if player != enemy:
            print("Killer is moving...")
            enemy = ai.next_move(player, enemy)