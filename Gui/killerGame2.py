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

KILLER_THEME_PATH = os.path.join(GUI_DIR, "Utilities", "killerTheme.mp3")

COLOR_BTN  = (226, 90, 86)
COLOR_TEXT = (255, 255, 255)
COLOR_GOAL = (60, 255, 60)

# Toggle with N key
DEBUG_SHOW_NODES = False

# ORIGINAL map image size (the JSON node coords are in this space)
MAP_IMG_W, MAP_IMG_H = 1423, 902


def start_killer_mode(username, map_file, mode, ai_depth=3, player_id=1):
    pygame.init()
    pygame.mixer.init()

    # ---------- MUSIC ----------
    theme = None
    if os.path.exists(KILLER_THEME_PATH):
        try:
            theme = pygame.mixer.Sound(KILLER_THEME_PATH)
            theme.set_volume(0.5)
            theme.play(-1)
        except pygame.error:
            theme = None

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

    # ---------- MAP IMAGE PICK + ENEMY SPRITES PICK ----------
    # IMPORTANT: use .lower() so it works with "maps/killerMap1.json" etc.
    mf = map_file.lower()

    if "killermap1" in mf:
        map_image = "KillerMap1.png"
        ENEMY_STAND_PATH = os.path.join(GUI_DIR, "Utilities", "killer_standing2.png")
        ENEMY_WALK_PATH  = os.path.join(GUI_DIR, "Utilities", "killer_walking2.png")
    elif "killermap2" in mf:
        map_image = "KillerMap2.png"
        ENEMY_STAND_PATH = os.path.join(GUI_DIR, "Utilities", "zombie_standing.png")
        ENEMY_WALK_PATH  = os.path.join(GUI_DIR, "Utilities", "zombie_walking.png")
    else:
        # fallback so map_image is ALWAYS set (fixes UnboundLocalError)
        map_image = "KillerMap1.png"
        ENEMY_STAND_PATH = os.path.join(GUI_DIR, "Utilities", "killer_standing2.png")
        ENEMY_WALK_PATH  = os.path.join(GUI_DIR, "Utilities", "killer_walking2.png")

    MAP_PATH = os.path.join(GUI_DIR, "Utilities", map_image)
    bg = pygame.transform.scale(pygame.image.load(MAP_PATH).convert(), (WIDTH, HEIGHT))

    # ---------- SPRITES ----------
    def load(path, size):
        return pygame.transform.scale(pygame.image.load(path).convert_alpha(), size)

    PLAYER_SIZE = 120
    PH = PLAYER_SIZE // 2

    # "fatter" enemy: independent width/height
    ENEMY_W = 420
    ENEMY_H = 260
    ENEMY_HALF_W = ENEMY_W // 2
    ENEMY_HALF_H = ENEMY_H // 2

    player_stand = load(p_stand, (PLAYER_SIZE, PLAYER_SIZE))
    player_walk  = load(p_walk,  (PLAYER_SIZE, PLAYER_SIZE))
    enemy_stand  = load(ENEMY_STAND_PATH, (ENEMY_W, ENEMY_H))
    enemy_walk   = load(ENEMY_WALK_PATH,  (ENEMY_W, ENEMY_H))

    # ---------- COORDINATE CONVERSION ----------
    # graph.nodes are in ORIGINAL image space (1423x902), scale to window (1200x650)
    def node_to_screen(n):
        x, y = graph.nodes[str(n)]["x"], graph.nodes[str(n)]["y"]
        sx = x * (WIDTH / MAP_IMG_W)
        sy = y * (HEIGHT / MAP_IMG_H)
        return pygame.Vector2(sx, sy)

    # ---------- DEBUG DRAW ----------
    def draw_debug_edges():
        if not hasattr(graph, "edges"):
            return
        for a, b, _ in graph.edges:
            pa = node_to_screen(a)
            pb = node_to_screen(b)
            pygame.draw.line(
                screen, (0, 255, 255),
                (int(pa.x), int(pa.y)),
                (int(pb.x), int(pb.y)),
                4
            )

    def draw_debug_nodes(player_node, enemy_node):
        for nid in graph.nodes:
            p = node_to_screen(nid)
            pygame.draw.circle(screen, (0, 255, 255), (int(p.x), int(p.y)), 5)
            label = small_font.render(str(nid), True, (255, 255, 0))
            screen.blit(label, (p.x + 6, p.y - 6))

        pp = node_to_screen(player_node)
        pygame.draw.circle(screen, (0, 255, 0), (int(pp.x), int(pp.y)), 12, 2)

        ep = node_to_screen(enemy_node)
        pygame.draw.circle(screen, (255, 0, 0), (int(ep.x), int(ep.y)), 12, 2)

    # ---------- DIRECTION-BASED NEIGHBOR ----------
    def best_neighbor(node, direction):
        origin = node_to_screen(node)
        best = None
        best_score = -1.0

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
    player_node = "1" if "1" in graph.nodes else list(graph.nodes.keys())[0]
    goal = str(graph.goal)

    # do NOT allow enemy spawn near player start (instant loss)
    banned = {"1", "2", "3", "4", "5", "6", goal}
    valid_spawns = [str(n) for n in graph.nodes.keys() if str(n) not in banned]
    if not valid_spawns:
        valid_spawns = [str(n) for n in graph.nodes.keys() if str(n) != player_node]
    enemy_node = random.choice(valid_spawns)

    player_pos = node_to_screen(player_node)
    enemy_pos  = node_to_screen(enemy_node)
    goal_pos   = node_to_screen(goal)

    player_target = None
    enemy_target = None
    facing_right = True
    phase = "player"

    PLAYER_SPEED = 4.0
    ENEMY_SPEED  = 3.5
    EPS = 1.5

    def move(pos, target, speed):
        delta = target - pos
        dist = delta.length()
        if dist <= speed + EPS:
            return target, True
        return pos + delta.normalize() * speed, False

    def end_game(win):
        stats_manager = StatsManager(username)

        # --- Update killer stats ---
        stats_manager.update_killer_stats(win)
        theme.stop()
        action = win_loss_screen(
            "win" if win else "lose",
            map_file=map_file,
            player_id=player_id
        )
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
        if phase == "player" and player_target is None and enemy_target is None:
            dir_vec = None
            if keys[pygame.K_w]:
                dir_vec = pygame.Vector2(0, -1)
            elif keys[pygame.K_s]:
                dir_vec = pygame.Vector2(0, 1)
            elif keys[pygame.K_a]:
                dir_vec = pygame.Vector2(-1, 0)
            elif keys[pygame.K_d]:
                dir_vec = pygame.Vector2(1, 0)

            if dir_vec is not None:
                nxt = best_neighbor(player_node, dir_vec)
                if nxt is not None:
                    player_target = nxt
                    facing_right = node_to_screen(nxt).x >= player_pos.x

        if player_target is not None:
            player_pos, done = move(player_pos, node_to_screen(player_target), PLAYER_SPEED)
            if done:
                player_node = player_target
                player_target = None

                if player_node == enemy_node:
                    return end_game(False)

                if player_node == goal:
                    return end_game(True)

                enemy_target = str(ai.next_move(player_node, enemy_node))
                phase = "killer"

        # ---------- ENEMY TURN ----------
        if enemy_target is not None:
            enemy_pos, done = move(enemy_pos, node_to_screen(enemy_target), ENEMY_SPEED)
            if done:
                enemy_node = enemy_target
                enemy_target = None
                phase = "player"

                if enemy_node == player_node:
                    return end_game(False)

        # ---------- RENDER ----------
        pygame.draw.circle(screen, COLOR_GOAL, (int(goal_pos.x), int(goal_pos.y)), 10)

        if DEBUG_SHOW_NODES:
            draw_debug_edges()
            draw_debug_nodes(player_node, enemy_node)

        enemy_img = enemy_walk if enemy_target else enemy_stand
        screen.blit(enemy_img, (enemy_pos.x - ENEMY_HALF_W, enemy_pos.y - ENEMY_HALF_H))

        p_img = player_walk if player_target else player_stand
        if not facing_right:
            p_img = pygame.transform.flip(p_img, True, False)
        screen.blit(p_img, (player_pos.x - PH, player_pos.y - PH))

        pygame.draw.rect(screen, COLOR_BTN, back_btn, border_radius=10)
        label = font.render("BACK", True, COLOR_TEXT)
        screen.blit(label, label.get_rect(center=back_btn.center))

        pygame.display.flip()
        clock.tick(60)
