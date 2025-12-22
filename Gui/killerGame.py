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
PROJECT_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
GUI_DIR = os.path.dirname(os.path.abspath(__file__))

MAP_PATH  = os.path.join(GUI_DIR, "Utilities", "KillerMap1 (1).png")
MASK_PATH = os.path.join(GUI_DIR, "Utilities", "KillerMap1_mask1.png")


PLAYER_STAND_PATH = os.path.join(GUI_DIR, "Utilities", "player_standing.png")
PLAYER_WALK_PATH  = os.path.join(GUI_DIR, "Utilities", "player_walking.png")

<<<<<<< Updated upstream
PLAYER2_STAND_PATH = os.path.join(GUI_DIR, "Utilities", "player2_standing.png")
PLAYER2_WALK_PATH  = os.path.join(GUI_DIR, "Utilities", "player2_walking.png")

KILLER_STAND_PATH = os.path.join(GUI_DIR, "Utilities", "killer_standing2.png")
KILLER_WALK_PATH  = os.path.join(GUI_DIR, "Utilities", "killer_walking2.png")
=======
KILLER_STAND_PATH = os.path.join(GUI_DIR, "Utilities", "killer_standing.png")
KILLER_WALK_PATH  = os.path.join(GUI_DIR, "Utilities", "killer_walking.png")
>>>>>>> Stashed changes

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


    # ---------------- LOAD BASE MAP SIZE ----------------
    if not os.path.exists(MAP_PATH):
        raise FileNotFoundError(f"Map not found: {MAP_PATH}")
    if not os.path.exists(MASK_PATH):
        raise FileNotFoundError(f"Mask not found: {MASK_PATH}")

    map_original  = pygame.image.load(MAP_PATH).convert()
    mask_original = pygame.image.load(MASK_PATH).convert()

    BASE_W, BASE_H = map_original.get_size()  # should be (1200, 650)

    # ---------------- SCREEN SIZE THAT FITS LAPTOP ----------------
    info = pygame.display.Info()
    max_w = info.current_w - 80
    max_h = info.current_h - 120

    # window will never exceed base, and will shrink if laptop is smaller
    W = min(BASE_W, max_w)
    H = min(BASE_H, max_h)

    screen = pygame.display.set_mode((W, H))
    pygame.display.set_caption("Som3a Wal Asdeka2 - Killer Mode")
    clock = pygame.time.Clock()

    font = pygame.font.SysFont("Arial", 22, bold=True)
    small_font = pygame.font.SysFont("Arial", 18, bold=False)

    # ---------------- SCALE MAP+MASK TO FIT WINDOW (KEEP ASPECT) ----------------
    scale = min(W / BASE_W, H / BASE_H)
    draw_w = int(BASE_W * scale)
    draw_h = int(BASE_H * scale)

    offset_x = (W - draw_w) // 2
    offset_y = (H - draw_h) // 2

    map_img  = pygame.transform.smoothscale(map_original,  (draw_w, draw_h))
    mask_img = pygame.transform.smoothscale(mask_original, (draw_w, draw_h))

    # IMPORTANT: use scaled mask array for collision checks
    mask_array = pygame.surfarray.array3d(mask_img)  # [x][y][rgb] in scaled size

    # ---------------- THEME MUSIC ----------------
    start_jingle = None
    if os.path.exists(KILLER_THEME_PATH):
        try:
            start_jingle = pygame.mixer.Sound(KILLER_THEME_PATH)
            start_jingle.set_volume(0.5)
            start_jingle.play(-1)
        except pygame.error:
            start_jingle = None

    def stop_audio():
        try:
            if start_jingle is not None:
                start_jingle.stop()
        except Exception:
            pass

    # ---------------- LOAD GRAPH ----------------
    stats_manager = StatsManager(username)
    graph = Graph()
    json_path = os.path.normpath(os.path.join(PROJECT_ROOT, map_file))
    graph.load_from_json(json_path)

    start_time = time.time()

    # ---------------- SPRITES ----------------
    def load_sprite(path, size):
        img = pygame.image.load(path).convert_alpha()
        return pygame.transform.smoothscale(img, size)

    # Scale sprites with screen (so they stay big even when window shrinks)
    sprite_size = int(170 * scale)
    sprite_size = max(80, sprite_size)  # don't become tiny
    SPRITE_HALF = sprite_size // 2

<<<<<<< Updated upstream
    if selected_player == 1:
        player_standing = load_sprite(PLAYER_STAND_PATH, (SPRITE_SIZE, SPRITE_SIZE))
        player_walking  = load_sprite(PLAYER_WALK_PATH,  (SPRITE_SIZE, SPRITE_SIZE))
    else:
        player_standing = load_sprite(PLAYER2_STAND_PATH, (SPRITE_SIZE, SPRITE_SIZE))
        player_walking  = load_sprite(PLAYER2_WALK_PATH,  (SPRITE_SIZE, SPRITE_SIZE))
=======
    player_standing = load_sprite(PLAYER_STAND_PATH, (sprite_size, sprite_size))
    player_walking  = load_sprite(PLAYER_WALK_PATH,  (sprite_size, sprite_size))
>>>>>>> Stashed changes

    killer_standing = load_sprite(KILLER_STAND_PATH, (sprite_size, sprite_size))
    killer_walking  = load_sprite(KILLER_WALK_PATH,  (sprite_size, sprite_size))

    # ---------------- TEXT HELPER ----------------
    def draw_text(surface, txt, x, y, color=COLOR_TEXT_UI, fnt=font):
        surface.blit(fnt.render(txt, True, color), (x, y))

    # ============================================================
    # AFFINE TRANSFORM (calibrated for BASE 1200x650)
    # sx_base = a*x + b*y + c  (in base screen coords)
    # sy_base = d*x + e*y + f
    # then scale+offset to fit window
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

        # base coords (designed for 1200x650)
        sx_base = a * x + b * y + c
        sy_base = d * x + e * y + f

        # scale into our draw rect, then add offset
        sx = (sx_base / BASE_W) * draw_w + offset_x
        sy = (sy_base / BASE_H) * draw_h + offset_y
        return pygame.Vector2(sx, sy)

    # ---------------- MASK WALKABLE ----------------
    # white roads => walkable
    def is_walkable_point(screen_x: float, screen_y: float) -> bool:
        mx = int(screen_x - offset_x)
        my = int(screen_y - offset_y)
        if mx < 0 or my < 0 or mx >= draw_w or my >= draw_h:
            return False
        r, g, b = mask_array[mx][my]
        return (r > 200 and g > 200 and b > 200)

    def is_walkable_for_sprite(center: pygame.Vector2, radius: int) -> bool:
        cx, cy = center.x, center.y
        samples = [
            (cx, cy),
            (cx + radius, cy),
            (cx - radius, cy),
            (cx, cy + radius),
            (cx, cy - radius),
            (cx + radius, cy + radius),
            (cx + radius, cy - radius),
            (cx - radius, cy + radius),
            (cx - radius, cy - radius),
        ]
        hits = sum(1 for x, y in samples if is_walkable_point(x, y))
        return hits >= 5  # majority

    def snap_to_nearest_road(pos: pygame.Vector2, max_r: int = 120) -> pygame.Vector2:
        if is_walkable_point(pos.x, pos.y):
            return pos
        cx, cy = int(pos.x), int(pos.y)
        for r in range(1, max_r + 1):
            for dx in range(-r, r + 1):
                for dy in (-r, r):
                    x, y = cx + dx, cy + dy
                    if is_walkable_point(x, y):
                        return pygame.Vector2(x, y)
            for dy in range(-r, r + 1):
                for dx in (-r, r):
                    x, y = cx + dx, cy + dy
                    if is_walkable_point(x, y):
                        return pygame.Vector2(x, y)
        return pos

    # ---------------- NODE DETECTION ----------------
    def get_current_node(pos: pygame.Vector2) -> str:
        closest_node = None
        min_dist = float("inf")
        for node_id in graph.nodes.keys():
            p = node_to_screen(node_id)
            dist = (pos.x - p.x) ** 2 + (pos.y - p.y) ** 2
            if dist < min_dist:
                min_dist = dist
                closest_node = str(node_id)
        return closest_node

    # ---------------- GAME STATE ----------------
    goal = str(graph.goal)
    all_nodes = [str(n) for n in graph.nodes.keys()]

    # player start
    player_node = "1" if "1" in graph.nodes else str(getattr(graph, "start", all_nodes[0]))
    player_pos = snap_to_nearest_road(node_to_screen(player_node))

    ai = EnemyAI(graph, depth=ai_depth)

    # safe killer spawn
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
    if safe_spawns:
        enemy_node = random.choice(safe_spawns)
    else:
        enemy_node = random.choice([n for n in all_nodes if n not in (player_node, goal)])

    enemy_pos = snap_to_nearest_road(node_to_screen(enemy_node))
    goal_pos = node_to_screen(goal)

    last_player_node = player_node
    facing_right = True

    # Movement
    PLAYER_SPEED = 6.0 * scale
    KILLER_SPEED = 5.0 * scale
    NODE_SNAP_DIST = 18.0 * scale

    # collision radius for mask check
    PLAYER_MASK_RADIUS = max(6, int(sprite_size * 0.20))
    KILLER_MASK_RADIUS = max(6, int(sprite_size * 0.18))

    killer_target_node = None
    killer_target_pos = None

    debug_show_mask = False  # press M

    # back button
    back_btn_rect = pygame.Rect(20, H - 80, 160, 60)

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
<<<<<<< Updated upstream
                    return "modes"

=======
                    end_game(player_won=False)
                    return
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_m:
                    debug_show_mask = not debug_show_mask
>>>>>>> Stashed changes

        keys = pygame.key.get_pressed()

        # ---------------- PLAYER MOVEMENT ----------------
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
            if is_walkable_for_sprite(next_pos, PLAYER_MASK_RADIUS):
                player_pos = next_pos
                player_is_moving = True

        # ---------------- NODE ARRIVAL ----------------
        current_player_node = get_current_node(player_pos)
        node_center = node_to_screen(current_player_node)

        if player_pos.distance_to(node_center) <= NODE_SNAP_DIST:
            player_pos = snap_to_nearest_road(node_center)

        current_player_node = get_current_node(player_pos)

        # killer moves after player enters a new node
        if current_player_node != last_player_node and killer_target_node is None:
            player_node = current_player_node

            if player_node == goal:
                end_game(player_won=True)
                return
            if player_node == enemy_node:
                end_game(player_won=False)
                return

            next_enemy = str(ai.next_move(player_node, enemy_node))
            killer_target_node = next_enemy
            killer_target_pos = snap_to_nearest_road(node_to_screen(killer_target_node))

            last_player_node = current_player_node

        # ---------------- KILLER SMOOTH MOVE ----------------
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
                if is_walkable_for_sprite(candidate, KILLER_MASK_RADIUS):
                    enemy_pos = candidate

            killer_is_moving = True

<<<<<<< Updated upstream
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

=======
        # catch
        if get_current_node(enemy_pos) == get_current_node(player_pos) and enemy_pos.distance_to(player_pos) <= (12 * scale):
            end_game(player_won=False)
            return
>>>>>>> Stashed changes

        # ---------------- RENDER ----------------
        screen.fill((0, 0, 0))

        # draw map at offsets
        screen.blit(map_img, (offset_x, offset_y))

        # debug mask overlay
        if debug_show_mask:
            dbg = mask_img.copy()
            dbg.set_alpha(140)
            screen.blit(dbg, (offset_x, offset_y))
            draw_text(screen, "DEBUG MASK (M to toggle)", 10, 10, fnt=small_font)

        # goal marker (optional)
        pygame.draw.circle(screen, COLOR_GOAL, (int(goal_pos.x), int(goal_pos.y)), max(8, int(12 * scale)))

        # killer sprite
        killer_sprite = killer_walking if killer_is_moving else killer_standing
        screen.blit(killer_sprite, (enemy_pos.x - SPRITE_HALF, enemy_pos.y - SPRITE_HALF))

        # player sprite
        player_sprite = player_walking if player_is_moving else player_standing
        if not facing_right:
            player_sprite = pygame.transform.flip(player_sprite, True, False)
        screen.blit(player_sprite, (player_pos.x - SPRITE_HALF, player_pos.y - SPRITE_HALF))

        # back button
        back_color = COLOR_BTN_HOVER if back_btn_rect.collidepoint(mouse_pos) else COLOR_BTN
        pygame.draw.rect(screen, back_color, back_btn_rect, border_radius=12)
        label = font.render("BACK", True, (255, 255, 255))
        screen.blit(label, label.get_rect(center=back_btn_rect.center))

        draw_text(
            screen,
            "WASD move | M debug mask | killer moves after reaching a node",
            210, H - 60,
            fnt=small_font
        )

        pygame.display.flip()
        clock.tick(60)
