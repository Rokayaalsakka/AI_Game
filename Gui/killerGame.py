import os
import time
import random
import pygame

from graphs.graph import Graph
from stats.stats_manager import StatsManager
from Killer.enemy import EnemyAI  # alpha-beta inside

from Gui.player_select_screen import player_select_screen
from Gui.win_loss_screen import win_loss_screen

# ---------------- PATH SETUP ----------------
SCRIPT_DIR = os.path.dirname(__file__)
BASE_DIR = os.path.dirname(SCRIPT_DIR)
GUI_DIR = os.path.dirname(os.path.abspath(__file__))

MAP_PATH = os.path.join(GUI_DIR, "Utilities", "KillerMap1.png")


PLAYER_STAND_PATH = os.path.join(GUI_DIR, "Utilities", "player_standing.png")
PLAYER_WALK_PATH  = os.path.join(GUI_DIR, "Utilities", "player_walking.png")

PLAYER2_STAND_PATH = os.path.join(GUI_DIR, "Utilities", "player2_standing.png")
PLAYER2_WALK_PATH  = os.path.join(GUI_DIR, "Utilities", "player2_walking.png")

KILLER_STAND_PATH = os.path.join(GUI_DIR, "Utilities", "killer_standing2.png")
KILLER_WALK_PATH  = os.path.join(GUI_DIR, "Utilities", "killer_walking2.png")

KILLER_THEME_PATH = os.path.join(GUI_DIR, "Utilities", "killerTheme.mp3")


# UI colors
COLOR_BTN = (226, 90, 86)
COLOR_BTN_HOVER = (240, 110, 105)
COLOR_TEXT_UI = (255, 255, 255)
COLOR_GOAL = (60, 255, 60)


def start_killer_mode(username, map_file, mode, ai_depth=3):

    pygame.init()
    pygame.mixer.init()
    selected_player = player_select_screen(mode="killer")
    if selected_player is None:
        return  


    # Theme music (MUST be inside function)
    start_jingle = None
    if os.path.exists(KILLER_THEME_PATH):
        try:
            start_jingle = pygame.mixer.Sound(KILLER_THEME_PATH)
            start_jingle.set_volume(0.5)
            start_jingle.play(-1)
        except pygame.error:
            start_jingle = None

    stats_manager = StatsManager(username)
    graph = Graph()
    map_path = os.path.normpath(os.path.join(BASE_DIR, map_file))
    graph.load_from_json(map_path)


    start_time = time.time()

    # ---------------- SCREEN ----------------
    screen_width, screen_height = 1200, 650
    main_screen = pygame.display.set_mode((screen_width, screen_height))
    pygame.display.set_caption("Som3a Wal Asdeka2 - Killer Mode")
    clock = pygame.time.Clock()

    font = pygame.font.SysFont("Arial", 22, bold=True)
    small_font = pygame.font.SysFont("Arial", 18, bold=False)
    back_btn_rect = pygame.Rect(20, screen_height - 70, 140, 55)

    # ---------------- MAP ----------------
    map_original = pygame.image.load(MAP_PATH).convert()
    map_img = pygame.transform.scale(map_original, (screen_width, screen_height))

    # ---------------- SPRITES ----------------
    def load_sprite(path, size=(150, 150)):
        img = pygame.image.load(path).convert_alpha()
        return pygame.transform.scale(img, size)

    SPRITE_SIZE = 150
    SPRITE_HALF = SPRITE_SIZE // 2

    if selected_player == 1:
        player_standing = load_sprite(PLAYER_STAND_PATH, (SPRITE_SIZE, SPRITE_SIZE))
        player_walking  = load_sprite(PLAYER_WALK_PATH,  (SPRITE_SIZE, SPRITE_SIZE))
    else:
        player_standing = load_sprite(PLAYER2_STAND_PATH, (SPRITE_SIZE, SPRITE_SIZE))
        player_walking  = load_sprite(PLAYER2_WALK_PATH,  (SPRITE_SIZE, SPRITE_SIZE))

    killer_standing = load_sprite(KILLER_STAND_PATH, (SPRITE_SIZE, SPRITE_SIZE))
    killer_walking  = load_sprite(KILLER_WALK_PATH,  (SPRITE_SIZE, SPRITE_SIZE))

    # ---------------- HELPERS ----------------
    def draw_text(surface, txt, x, y, color=COLOR_TEXT_UI, fnt=font):
        surface.blit(fnt.render(txt, True, color), (x, y))

    # ============================================================
    # FIXED AFFINE TRANSFORM (your calibration)
    # sx = a*x + b*y + c
    # sy = d*x + e*y + f
    # ============================================================
    affine = (
        0.20394964188670858,     # a
        -0.00019321628035359655, # b
        -32.29025817136384,      # c
        0.028583821452384195,    # d
        0.12985962245753901,     # e
        -104.40884063062353      # f
    )

    def node_to_screen(node_id: str) -> pygame.Vector2:
        dct = graph.nodes[str(node_id)]
        x, y = dct["x"], dct["y"]
        a, b, c, d, e, f = affine
        sx = a * x + b * y + c
        sy = d * x + e * y + f
        return pygame.Vector2(sx, sy)

    # ============================================================
    # ROAD / WALKABLE MASK (same concept as your other mode)
    # ============================================================
    # Instead of hardcoding colors, we use the same "gray tolerance + brightness" logic.
    # Build a FAST pixel array from the SCREEN-SIZED map.
    road_surf = map_img  # already screen sized
    road_array = pygame.surfarray.array3d(road_surf)  # [x][y][rgb]

    def is_walkable_screen(x: float, y: float) -> bool:
        ix, iy = int(x), int(y)
        if ix < 0 or iy < 0 or ix >= screen_width or iy >= screen_height:
            return False

        r, g, b = road_array[ix][iy]
        r, g, b = int(r), int(g), int(b)

        brightness = (r + g + b) / 3.0
        sat = max(r, g, b) - min(r, g, b)  # cheap saturation

        # Roads are generally: DARK + low saturation (gray-ish), OR very bright paving highlights
        if (brightness < 160 and sat < 55):
            return True
        if brightness > 190:
            return True

        return False


    def is_walkable_with_radius(x: float, y: float, radius: int = 5) -> bool:
        # Helps if sprite center isn't exactly on road pixel
        for dx in range(-radius, radius + 1):
            for dy in range(-radius, radius + 1):
                if is_walkable_screen(x + dx, y + dy):
                    return True
        return False
    

    def snap_to_nearest_walkable(pos: pygame.Vector2, max_r: int = 30) -> pygame.Vector2:
        # If already walkable, keep it
        if is_walkable_with_radius(pos.x, pos.y, radius=2):
            return pos

        # Spiral / square search around the point
        cx, cy = int(pos.x), int(pos.y)
        for r in range(1, max_r + 1):
            for dx in range(-r, r + 1):
                for dy in (-r, r):
                    x, y = cx + dx, cy + dy
                    if is_walkable_screen(x, y):
                        return pygame.Vector2(x, y)
            for dy in range(-r, r + 1):
                for dx in (-r, r):
                    x, y = cx + dx, cy + dy
                    if is_walkable_screen(x, y):
                        return pygame.Vector2(x, y)

        # If we found nothing, return original (won't crash)
        return pos


    # ---------------- GAME STATE ----------------
    goal = str(graph.goal)
    all_nodes = [str(n) for n in graph.nodes.keys()]
    

    # Force start at node "1"
    player_node = "1" if "1" in graph.nodes else str(getattr(graph, "start", all_nodes[0]))
    player_pos = node_to_screen(player_node)

    player_pos = snap_to_nearest_walkable(player_pos, max_r=40)


    ai = EnemyAI(graph, depth=ai_depth)

    # Safe killer spawn
    start_neighbors = [str(n) for n, _ in graph.neighbors(player_node)]

    def is_safe_spawn(candidate: str) -> bool:
        if candidate in (player_node, goal):
            return False
        if ai.bfs_distance(candidate, player_node) <= 1:
            return False
        for nb in start_neighbors:
            if ai.bfs_distance(candidate, nb) <= 1:
                return False
        return True

    safe_spawns = [n for n in all_nodes if is_safe_spawn(n)]
    enemy_node = random.choice(safe_spawns) if safe_spawns else random.choice([n for n in all_nodes if n != player_node])
    enemy_pos = node_to_screen(enemy_node)

    enemy_pos = snap_to_nearest_walkable(enemy_pos, max_r=40)


    goal_pos = node_to_screen(goal)

    # Movement + animation
    facing_right = True

    PLAYER_SPEED = 4.5   # continuous movement like your other mode
    KILLER_SPEED = 3.8   # killer slightly slower visually (still moves per turn)
    ARRIVE_EPS = 2.0

    # Turn system:
    # Player moves freely with WASD, BUT when they "reach" a neighbor node, killer moves one node.
    player_target_node = None
    killer_target_node = None
    killer_target_pos = None

    # Helper: closest node detection (like your other mode)
    def get_current_node(pos: pygame.Vector2) -> str:
        closest_node = None
        min_dist = float("inf")
        for node_id, data in graph.nodes.items():
            p = node_to_screen(node_id)
            dist = (pos.x - p.x) ** 2 + (pos.y - p.y) ** 2
            if dist < min_dist:
                min_dist = dist
                closest_node = str(node_id)
        return closest_node

    # Use this to know when player "arrived" at a node
    NODE_SNAP_DIST = 14.0

    # ---------------- end game ----------------
    def stop_audio():
        try:
            if start_jingle is not None:
                start_jingle.stop()
        except Exception:
            pass

    def end_game(player_won: bool):
        end_time = time.time()

        stats_manager.update_after_game(
            map_id=map_file,
            mode=mode,
            pet_name="Killer Mode",
            player_won=player_won,
            time_taken=end_time - start_time
        )

        stop_audio()

        result = win_loss_screen("win" if player_won else "lose")
        return result


    # ---------------- MAIN LOOP ----------------
    running = True
    while running:
        mouse_pos = pygame.mouse.get_pos()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"

                return
            if event.type == pygame.MOUSEBUTTONDOWN:
                if back_btn_rect.collidepoint(mouse_pos):
                    return "modes"


        keys = pygame.key.get_pressed()

        # ---------------- PLAYER CONTINUOUS MOVEMENT (WASD) ----------------
        move_vec = pygame.Vector2(0, 0)
        if keys[pygame.K_a]:
            move_vec.x = -1
            facing_right = False
        if keys[pygame.K_d]:
            move_vec.x = 1
            facing_right = True
        if keys[pygame.K_w]:
            move_vec.y = -1
        if keys[pygame.K_s]:
            move_vec.y = 1

        player_is_moving = False
        if move_vec.length() > 0:
            step = move_vec.normalize() * PLAYER_SPEED
            next_pos = player_pos + step
            if is_walkable_with_radius(next_pos.x, next_pos.y, radius=12):
                player_pos = next_pos
                player_is_moving = True


        # ---------------- KILLER MOVEMENT (node to node) ----------------
        killer_is_moving = False
        if killer_target_node is not None and killer_target_pos is not None:
            delta = killer_target_pos - enemy_pos
            dist = delta.length()
            if dist <= KILLER_SPEED or dist == 0:
                enemy_pos = killer_target_pos
                enemy_node = killer_target_node
                killer_target_node = None
                killer_target_pos = None
            else:
                step = delta.normalize() * KILLER_SPEED
                candidate = enemy_pos + step

                # Keep killer on roads too (if blocked, he just slows/stops this frame)
                if is_walkable_with_radius(candidate.x, candidate.y, radius=6):
                    enemy_pos = candidate

            killer_is_moving = True

        # ---------------- TURN TRIGGER: when player reaches a node ----------------
        current_player_node = get_current_node(player_pos)

        # Snap to node center if close
        node_center = node_to_screen(current_player_node)
        if player_pos.distance_to(node_center) <= NODE_SNAP_DIST:
            player_pos = node_center

        # If player arrived at a new node and killer is idle -> killer chooses move
        # (prevents killer moving every frame)
        if killer_target_node is None:
            # Detect if player is exactly at a node center
            if player_pos.distance_to(node_center) <= 0.001:
                # If player is at a node, killer makes one move to next node
                # BUT only if the player actually moved recently (avoid infinite killer moves)
                # We'll use the fact that player_is_moving was true this frame OR keys pressed.
                if move_vec.length() > 0:
                    player_node = current_player_node

                    # win check
                    if player_node == goal:
                        result = end_game(player_won=True)
                        return result


                    # lose check (player walked into killer)
                    if player_node == enemy_node:
                        result = end_game(player_won=False)
                        return result


                    # killer chooses next node via alpha-beta
                    next_enemy = str(ai.next_move(player_node, enemy_node))
                    killer_target_node = next_enemy
                    killer_target_pos = node_to_screen(killer_target_node)

        # lose check (killer reached player)
        if get_current_node(enemy_pos) == get_current_node(player_pos) and enemy_pos.distance_to(player_pos) <= 2:
            result = end_game(player_won=False)
            return result


        # ---------------- RENDER ----------------
        main_screen.blit(map_img, (0, 0))

        # goal marker (optional)
        pygame.draw.circle(main_screen, COLOR_GOAL, (int(goal_pos.x), int(goal_pos.y)), 10)

        # killer
        killer_sprite = killer_walking if killer_is_moving else killer_standing
        main_screen.blit(killer_sprite, (enemy_pos.x - SPRITE_HALF, enemy_pos.y - SPRITE_HALF))

        # player
        player_sprite = player_walking if player_is_moving else player_standing
        if not facing_right:
            player_sprite = pygame.transform.flip(player_sprite, True, False)
        main_screen.blit(player_sprite, (player_pos.x - SPRITE_HALF, player_pos.y - SPRITE_HALF))

        # UI
        back_color = COLOR_BTN_HOVER if back_btn_rect.collidepoint(mouse_pos) else COLOR_BTN
        pygame.draw.rect(main_screen, back_color, back_btn_rect, border_radius=12)
        label = font.render("BACK", True, (255, 255, 255))
        main_screen.blit(label, label.get_rect(center=back_btn_rect.center))

        draw_text(main_screen, "WASD move (roads only) | killer moves after you reach a node", 180, screen_height - 52, fnt=small_font)

        pygame.display.flip()
        clock.tick(60)
