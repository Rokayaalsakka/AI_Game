import math

def manhattan(a, b):
    return abs(a[0]-b[0]) + abs(a[1]-b[1])

class GameState:
    def __init__(self, player_pos, killer_pos, goal_pos, grid):
        self.player_pos = player_pos
        self.killer_pos = killer_pos
        self.goal_pos = goal_pos
        self.grid = grid

    def clone(self):
        return GameState(self.player_pos, self.killer_pos, self.goal_pos, self.grid)

def get_neighbors(pos, grid):
    x, y = pos
    moves = []
    for dx, dy in [(1,0),(-1,0),(0,1),(0,-1)]:
        nx, ny = x + dx, y + dy
        if 0 <= nx < len(grid) and 0 <= ny < len(grid[0]) and grid[nx][ny] == 0:
            moves.append((nx, ny))
    return moves

def evaluate_state(state):
    if state.player_pos == state.killer_pos:
        return -10000
    if state.player_pos == state.goal_pos:
        return 10000

    dist_goal = manhattan(state.player_pos, state.goal_pos)
    dist_killer = manhattan(state.killer_pos, state.player_pos)

    score = 0
    score -= dist_goal * 10
    score += dist_killer * 5
    score -= (20 - dist_killer) * 4
    return score

def alpha_beta(state, depth, alpha, beta, maximizing_player):
    if depth == 0 or state.player_pos == state.goal_pos or state.player_pos == state.killer_pos:
        return evaluate_state(state)

    if maximizing_player:  
        max_eval = -math.inf
        for move in get_neighbors(state.player_pos, state.grid):
            new_state = state.clone()
            new_state.player_pos = move
            eval_score = alpha_beta(new_state, depth-1, alpha, beta, False)
            max_eval = max(max_eval, eval_score)
            alpha = max(alpha, eval_score)
            if beta <= alpha:
                break
        return max_eval

    else:
        min_eval = math.inf
        for move in get_neighbors(state.killer_pos, state.grid):
            new_state = state.clone()
            new_state.killer_pos = move
            eval_score = alpha_beta(new_state, depth-1, alpha, beta, True)
            min_eval = min(min_eval, eval_score)
            beta = min(beta, eval_score)
            if beta <= alpha:
                break
        return min_eval
