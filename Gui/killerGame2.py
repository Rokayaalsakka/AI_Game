import os
import time
import random
import pygame

from graphs.graph import Graph
from stats.stats_manager import StatsManager
from Killer.enemy import EnemyAI
from Gui.win_loss_screen import win_loss_screen


# ---------------- PATH SETUP ----------------
SCRIPT_DIR = os.path.dirname(__file__)
BASE_DIR = os.path.dirname(SCRIPT_DIR)
GUI_DIR = os.path.dirname(os.path.abspath(__file__))

MAP_PATH = os.path.join(GUI_DIR, "Utilities", "killerMap1 (1).png")

KILLER_STAND_PATH = os.path.join(GUI_DIR, "Utilities", "killer_standing2.png")
KILLER_WALK_PATH  = os.path.join(GUI_DIR, "Utilities", "killer_walking2.png")
KILLER_THEME_PATH = os.path.join(GUI_DIR, "Utilities", "killerTheme.mp3")

COLOR_BTN = (226, 90, 86)
COLOR_BTN_HOVER = (240, 110, 105)
COLOR_TEXT = (255, 255, 255)
COLOR_GOAL = (60, 255, 60)

DEBUG_SHOW_NODES = False


def start_killer_mode(username, map_file, mode, ai_depth=3, player_id=1):
    pygame.init()
    pygame.mixer.init()

    # ---------- MUSIC ----------
    theme = pygame.mixer.Sound(KILLER_THEME_PATH)
    theme.set_volume(0.5)
    theme.play(-1)

    # ---------- PLAYER SPRITES ----------
    if player_id == 2:
        p_stand = os.path.join(GUI_DIR, "Utilities", "player2_standing.png")
        p_walk  = os.path.join(GUI_DIR, "Utilities", "player2_walking.png")
        if not os.path.exists(p_walk):
            p_walk = p_stand
    else:
        p_stand = os.path.join(GUI_DIR, "Utilities", "player_standing.png")
        p_walk  = os.path.join(GUI_DIR, "Utilities", "player_walking.png")

    # ---------- GRAPH ----------
    graph = Graph()
    graph.load_from_json(os.path.join(BASE_DIR, map_file))
    ai = EnemyAI(graph, depth=ai_depth)

    start_time = time.time()

    # ---------- SCREEN ----------
    WIDTH, HEIGHT = 1200, 650
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Killer Mode")
    clock = pygame.time.Clock()

    font = pygame.font.SysFont("Arial", 22, bold=True)
    small_font = pygame.font.SysFont("Arial", 14)

    back_btn = pygame.Rect(20, HEIGHT - 70, 140, 55)

    # ---------- MAP ----------
    bg = pygame.transform.scale(
        pygame.image.load(MAP_PATH).convert(),
        (WIDTH, HEIGHT)
    )

    # ---------- SPRITES ----------
    def load(path, size):
        return pygame.transform.scale(
            pygame.image.load(path).convert_alpha(),
            size
        )

    PLAYER_SIZE = 140
    KILLER_WIDTH  = 500   # ← makes him FAT
    KILLER_HEIGHT = 200 
    PH = PLAYER_SIZE // 2

    player_stand = load(p_stand, (PLAYER_SIZE, PLAYER_SIZE))
    player_walk  = load(p_walk,  (PLAYER_SIZE, PLAYER_SIZE))
    killer_stand = load(KILLER_STAND_PATH, (KILLER_WIDTH, KILLER_HEIGHT))
    killer_walk  = load(KILLER_WALK_PATH,  (KILLER_WIDTH, KILLER_HEIGHT))

    KILLER_HALF_W = KILLER_WIDTH // 2
    KILLER_HALF_H = KILLER_HEIGHT // 2


    # ---------- AFFINE TRANSFORM ----------
    affine = (
        0.20394964188670858,
        -0.00019321628035359655,
        -32.29025817136384,
        0.028583821452384195,
        0.12985962245753901,
        -104.40884063062353
    )

    def node_to_screen(n):
        x, y = graph.nodes[str(n)]["x"], graph.nodes[str(n)]["y"]
        a, b, c, d, e, f = affine
        return pygame.Vector2(a * x + b * y + c, d * x + e * y + f)

    # ---------- NODE DEBUG DRAW ----------
    def draw_debug_nodes():
        for nid in graph.nodes:
            p = node_to_screen(nid)
            pygame.draw.circle(screen, (0, 255, 255), (int(p.x), int(p.y)), 5)
            label = small_font.render(str(nid), True, (255, 255, 0))
            screen.blit(label, (p.x + 6, p.y - 6))

        # highlight player node
        pp = node_to_screen(player_node)
        pygame.draw.circle(screen, (0, 255, 0), (int(pp.x), int(pp.y)), 12, 2)

        # highlight killer node
        kp = node_to_screen(enemy_node)
        pygame.draw.circle(screen, (255, 0, 0), (int(kp.x), int(kp.y)), 12, 2)

    # ---------- DIRECTION-BASED NEIGHBOR ----------
    def best_neighbor(node, direction):
        origin = node_to_screen(node)
        best = None
        best_score = -1

        for n, _ in graph.neighbors(node):
            v = node_to_screen(n) - origin
            if v.length_squared() == 0:
                continue
            score = v.normalize().dot(direction)
            if score > best_score:
                best_score = score
                best = str(n)

        return best if best_score > 0.2 else None

    # ---------- GAME STATE ----------
    player_node = "1"
    enemy_node = random.choice([n for n in graph.nodes if n != "1"])
    goal = str(graph.goal)

    player_pos = node_to_screen(player_node)
    enemy_pos  = node_to_screen(enemy_node)
    goal_pos   = node_to_screen(goal)

    player_target = None
    enemy_target = None
    phase = "player"
    facing_right = True

    PLAYER_SPEED = 7.0
    KILLER_SPEED = 6.5
    EPS = 1.5

    # ---------- HELPERS ----------
    def move(pos, target, speed):
        delta = target - pos
        if delta.length() <= speed + EPS:
            return target, True
        return pos + delta.normalize() * speed, False

    def end_game(win):
        StatsManager(username).update_after_game(
            map_id=map_file,
            mode=mode,
            pet_name="Killer Mode",
            player_won=win,
            time_taken=time.time() - start_time
        )
        theme.stop()
        action = win_loss_screen("win" if win else "lose")
        pygame.quit()
        return action

    # ---------- MAIN LOOP ----------
    global DEBUG_SHOW_NODES
    while True:
        screen.blit(bg, (0, 0))

        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                return end_game(False)

            if e.type == pygame.MOUSEBUTTONDOWN:
                if back_btn.collidepoint(e.pos):
                    return end_game(False)

            if e.type == pygame.KEYDOWN:
                if e.key == pygame.K_n:
                    DEBUG_SHOW_NODES = not DEBUG_SHOW_NODES

        keys = pygame.key.get_pressed()

        # ---------- PLAYER TURN ----------
        if phase == "player" and player_target is None:
            dir_vec = None
            if keys[pygame.K_w]:
                dir_vec = pygame.Vector2(0, -1)
            elif keys[pygame.K_s]:
                dir_vec = pygame.Vector2(0, 1)
            elif keys[pygame.K_a]:
                dir_vec = pygame.Vector2(-1, 0)
            elif keys[pygame.K_d]:
                dir_vec = pygame.Vector2(1, 0)

            if dir_vec:
                nxt = best_neighbor(player_node, dir_vec)
                if nxt:
                    player_target = nxt
                    facing_right = node_to_screen(nxt).x >= player_pos.x

        if player_target:
            player_pos, done = move(player_pos, node_to_screen(player_target), PLAYER_SPEED)
            if done:
                player_node = player_target
                player_target = None

                if player_node == goal:
                    return end_game(True)

                enemy_target = ai.next_move(player_node, enemy_node)
                phase = "killer"

        # ---------- KILLER TURN ----------
        if enemy_target:
            enemy_pos, done = move(enemy_pos, node_to_screen(enemy_target), KILLER_SPEED)
            if done:
                enemy_node = enemy_target
                enemy_target = None
                phase = "player"

                if enemy_node == player_node:
                    return end_game(False)

        # ---------- RENDER ----------
        pygame.draw.circle(screen, COLOR_GOAL, goal_pos, 10)

        if DEBUG_SHOW_NODES:
            draw_debug_nodes()

        killer_img = killer_walk if enemy_target else killer_stand
        screen.blit(
            killer_img,
            (enemy_pos.x - KILLER_HALF_W, enemy_pos.y - KILLER_HALF_H)
        )


        p_img = player_walk if player_target else player_stand
        if not facing_right:
            p_img = pygame.transform.flip(p_img, True, False)
        screen.blit(p_img, player_pos - (PH, PH))

        pygame.draw.rect(screen, COLOR_BTN, back_btn, border_radius=10)
        screen.blit(
            font.render("BACK", True, COLOR_TEXT),
            font.render("BACK", True, COLOR_TEXT).get_rect(center=back_btn.center)
        )

        pygame.display.flip()
        clock.tick(60)
