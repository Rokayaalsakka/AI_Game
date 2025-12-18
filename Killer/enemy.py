
import math
from collections import deque

class EnemyAI:
    def __init__(self, graph, depth=3):
        self.graph = graph
        self.depth = depth

    def bfs_distance(self, start, target):
        if start == target:
            return 0
        visited = {start}
        queue = deque([(start, 0)])

        while queue:
            node, dist = queue.popleft()
            if node == target:
                return dist

            for neigh, _ in self.graph.neighbors(node):
                if neigh not in visited:
                    visited.add(neigh)
                    queue.append((neigh, dist + 1))
        return 999

    def evaluate(self, player, enemy):
        if player == enemy:
            return 10000 
        
        return -self.bfs_distance(enemy, player)

    def alpha_beta(self, player, enemy, depth, alpha, beta, maximizing):
        if depth == 0 or player == enemy:
            return self.evaluate(player, enemy), enemy

        if maximizing: 
            best_val = -math.inf
            best_move = enemy
            for neigh, _ in self.graph.neighbors(enemy):
                val, _ = self.alpha_beta(player, neigh, depth-1, alpha, beta, False)
                if val > best_val:
                    best_val = val
                    best_move = neigh
                alpha = max(alpha, best_val)
                if beta <= alpha:
                    break
            return best_val, best_move
        else:         
            best_val = math.inf
            for neigh, _ in self.graph.neighbors(player):
                val, _ = self.alpha_beta(neigh, enemy, depth-1, alpha, beta, True)
                if val < best_val:
                    best_val = val
                beta = min(beta, best_val)
                if beta <= alpha:
                    break
            return best_val, None

    def next_move(self, player, enemy):
        _, move = self.alpha_beta(player, enemy, self.depth, -math.inf, math.inf, True)
        return move