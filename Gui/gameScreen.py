import pygame
import os
import sys
import time
from pets.bfs import BFSPet
from pets.dfs import DFSPet
from pets.Astar import AStarPet
from pets.greedy import GreedyPet
from pets.IDA import IDAStarPet
from pets.ucs import UCSPet
from graphs.graph import Graph
from pets.PetRecommendations import PetRecommendations
from stats.stats_manager import StatsManager
from Obstacles.obstacle_manager import ObstacleManager
# 1. PATH SETUP (Adjusted to look in the root folder)

# ===================== PATH SETUP =====================
SCRIPT_DIR = os.path.dirname(__file__)
BASE_DIR = os.path.dirname(SCRIPT_DIR)
GUI_DIR = os.path.dirname(os.path.abspath(__file__))

UTILS_DIR = os.path.join(GUI_DIR, "Utilities")
SPEECH_BOX_PATH = os.path.join(UTILS_DIR, "MessageBox.png")

# load obstacle images
OBSTACLE_IMAGES = {
    "bees": pygame.image.load(os.path.join(GUI_DIR, "Utilities", "bees.png")).convert_alpha(),
    "car": pygame.image.load(os.path.join(GUI_DIR, "Utilities", "car.png")).convert_alpha(),
    "construction": pygame.image.load(os.path.join(GUI_DIR, "Utilities", "construction.png")).convert_alpha()
}

# optionally resize images
for kind in OBSTACLE_IMAGES:
    OBSTACLE_IMAGES[kind] = pygame.transform.scale(OBSTACLE_IMAGES[kind], (80, 80))

# 2. COLOR PALETTE & CONFIG
COLOR_ORIGINAL_BG     = (23, 156, 255)
PET_IMAGES = {
    "BFS Pet": "1.png",
    "DFS Pet": "2.png",
    "A* Pet": "3.png",
    "Greedy Pet": "4.png",
    "IDA* Pet": "5.png",
    "UCS Pet": "6.png"
}

# ===================== MAP CONFIGS =====================
MAP_CONFIGS = {

    "maps/map.json": {
        "map_image": "map.png",
        "standing": "standing.png",
        "walking": "walking.png",
        "music": "walking.mp3",
        "bg_color": (23, 156, 255),
        "flash_colors": [
            (23, 156, 255),
            (255, 100, 100),
            (100, 255, 100),
            (200, 100, 255)
        ],
        "walkable_colors": {
            (76, 77, 77),
            (224, 217, 203)
        },
        "spawn": (5815, 3803),
        "win_bg": "winningmap1.png",
        "lose_bg": "losingmap1.png"
    },

    "maps/map1.json": {
        "map_image": "WeddingMap.png",
        "standing": "weddingStanding.png",
        "walking": "weddingWalking.png",
        "music": "wedding.mp3",
        "bg_color": (255, 200, 220),
        "flash_colors": [
            (255, 180, 200),
            (255, 220, 240)
        ],
        "walkable_colors": {
            (230, 210, 200),   # light tiles
            (200, 180, 170)    # carpet
        },
        "spawn": (3162, 3199),
        "win_bg": "winningmap2.png",
        "lose_bg": "losingmap2.png"

    },


    }


# ===================== DEFAULT FALLBACK =====================
DEFAULT_MAP = MAP_CONFIGS["maps/map.json"]

MAP_PATH   = os.path.join(UTILS_DIR, DEFAULT_MAP["map_image"])
STAND_PATH = os.path.join(UTILS_DIR, DEFAULT_MAP["standing"])
WALK_PATH  = os.path.join(UTILS_DIR, DEFAULT_MAP["walking"])
MUSIC_PATH = os.path.join(UTILS_DIR, DEFAULT_MAP["music"])

COLOR_ORIGINAL_BG = DEFAULT_MAP["bg_color"]
FLASH_COLORS = DEFAULT_MAP["flash_colors"]
WALKABLE_COLORS = DEFAULT_MAP["walkable_colors"]

# ===================== UI COLORS (GLOBAL) =====================
COLOR_BTN             = (226, 90, 86)
COLOR_BTN_HOVER       = (240, 110, 105)
COLOR_VIEWPORT_BORDER = (255, 255, 255)
COLOR_MAP_BOX         = (40, 40, 60)
COLOR_MAP_BORDER      = (255, 255, 255)
COLOR_PLAYER_DOT      = (255, 255, 0)
COLOR_CLOSE_X         = (50, 50, 50)
COLOR_TEXT_UI         = (255, 255, 255)



def start_game(username, map_file, mode, pet_name):
    
    pygame.init()
    pygame.mixer.init()
    stats_manager = StatsManager(username)
    graph = Graph()
    map_path = os.path.join(BASE_DIR, map_file)
    graph.load_from_json(map_path)
    player_pos = pygame.Vector2(5815,3803)
    camera_pos = pygame.Vector2(0, 0)
    obstacle_manager = ObstacleManager(graph, player_pos, graph.goal,OBSTACLE_IMAGES)
    map_cfg = MAP_CONFIGS.get(map_file, DEFAULT_MAP)

    start_time = time.time()                # <-- Track start time
    current_pet_name = pet_name

    if pet_name == "BFS Pet":
        pet_ai = BFSPet(graph, stats_manager)
    elif pet_name == "DFS Pet":
        pet_ai = DFSPet(graph, stats_manager)
    elif pet_name == "A* Pet":
        pet_ai = AStarPet(graph, stats_manager, goal=graph.goal)
    elif pet_name == "Greedy Pet":
        pet_ai = GreedyPet(graph, stats_manager, goal=graph.goal)
    elif pet_name == "IDA* Pet":
        pet_ai = IDAStarPet(graph, stats_manager, goal=graph.goal) 
    elif pet_name == "UCS Pet":
        pet_ai = UCSPet(graph, stats_manager)

    # ---------------- SCREEN ----------------
    screen_width, screen_height = 1200, 650
    main_screen = pygame.display.set_mode((screen_width, screen_height))
    pygame.display.set_caption("GameScreen-EducationalMode")
    clock = pygame.time.Clock()
    # ---------------- UI POSITIONS ----------------
    UI_MARGIN = 20

    VIEW_MAP_POS = (screen_width - 240, UI_MARGIN)     # top-right

    SPEECH_BOX_POS = (screen_width - 420, 120)         # under view map
    PET_POS = (screen_width - 260, SPEECH_BOX_POS[1] + 200 + 10)
    BACK_BTN_POS = (UI_MARGIN, screen_height - 70)


    font = pygame.font.SysFont("Arial", 24, bold=True)
    coord_font = pygame.font.SysFont("Courier New", 30, bold=True)

    # ---------------- VIEWPORT ----------------
    view_w, view_h = 600, 500
    view_x, view_y = 50, (screen_height - view_h) // 2
    game_view = pygame.Surface((view_w, view_h))

    overlay_w, overlay_h = 1000, 550
    overlay_x, overlay_y = (screen_width - overlay_w) // 2, (screen_height - overlay_h) // 2
    overlay_rect = pygame.Rect(overlay_x, overlay_y, overlay_w, overlay_h)

    view_btn_rect = pygame.Rect(screen_width - 250, 20, 150, 60)
    close_btn_rect = pygame.Rect(overlay_x + overlay_w - 50, overlay_y + 10, 40, 40)
    speech_box_img = pygame.image.load(SPEECH_BOX_PATH).convert_alpha()
    speech_box_img = pygame.transform.scale(speech_box_img, (350,200))
    back_btn_rect = pygame.Rect(20, screen_height - 60, 120, 50)
    close_btn_rect = pygame.Rect(
        overlay_x + overlay_w - 50,
        overlay_y + 10,
        40,
        40
    )

    # ---------------- ASSETS ----------------
    zoom_factor = 1

    map_img_path = os.path.join(GUI_DIR, "Utilities", map_cfg["map_image"])
    img = pygame.image.load(map_img_path).convert()

    map_img = pygame.transform.scale(
        img,
        (int(img.get_width() * zoom_factor), int(img.get_height() * zoom_factor))
    )
    overlay_map_img = pygame.transform.scale(img, (overlay_w - 60, overlay_h - 100))

    def load_char_img(path):
        img = pygame.image.load(path).convert_alpha()
        return pygame.transform.scale(img, (100, 100))

    char_standing = load_char_img(
    os.path.join(GUI_DIR, "Utilities", map_cfg["standing"])
    )
    char_walking = load_char_img(
        os.path.join(GUI_DIR, "Utilities", map_cfg["walking"])
    )

    world_w, world_h = map_img.get_size()

    def load_pet_img(path):
        img = pygame.image.load(path).convert_alpha()
        return pygame.transform.scale(img, (200, 200))
    pet_img_path = os.path.join(GUI_DIR, "Utilities", PET_IMAGES[pet_name])
    pet_current = load_pet_img(pet_img_path)


    def is_walkable(world_x, world_y):
        walkable_colors = map_cfg["walkable_colors"]

        map_x = int(world_x / zoom_factor)
        map_y = int(world_y / zoom_factor)

        if map_x < 0 or map_y < 0 or map_x >= img.get_width() or map_y >= img.get_height():
            return False

        r, g, b = img.get_at((map_x, map_y))[:3]

        # 1️⃣ Explicit map-defined walkable colors
        if (r, g, b) in walkable_colors:
            return True

        # 2️⃣ Existing gray-road logic (UNCHANGED)
        gray_tolerance = 18
        if abs(r - g) <= gray_tolerance and abs(r - b) <= gray_tolerance:
            return True

        # 3️⃣ Existing brightness logic (UNCHANGED)
        brightness = (r + g + b) / 3
        if brightness > 180:
            return True

        return False


    # ---------------- MUSIC ----------------
    music_loaded = False
    music_path = os.path.join(GUI_DIR, "Utilities", map_cfg["music"])
    if os.path.exists(music_path):
        pygame.mixer.music.load(music_path)
        pygame.mixer.music.set_volume(0.5)
        pygame.mixer.music.play(-1)
        pygame.mixer.music.pause()
        music_loaded = True

    # ---------------- STATE ----------------
    player_pos = pygame.Vector2(*map_cfg["spawn"])

    camera_pos = pygame.Vector2(0, 0)

    COLOR_ORIGINAL_BG = map_cfg["bg_color"]
    FLASH_COLORS = map_cfg["flash_colors"]
    current_bg_color = COLOR_ORIGINAL_BG

    last_color_change = 0
    color_index = 0

    show_map_overlay = False
    music_is_playing = False
    facing_right = True
    speed = 5

    # ---------------- SPEECH BUBBLE FUNCTION ----------------
    def draw_speech_box(surface, box_img, text, x, y):
        if not text:
            return
        surface.blit(box_img, (x, y))

        padding = 16
        max_width = box_img.get_width() - padding * 2

        words = text.split(" ")
        lines = []
        line = ""

        for word in words:
            test = line + word + " "
            if font.size(test)[0] <= max_width:
                line = test
            else:
                lines.append(line)
                line = word + " "
        lines.append(line)

        for i, l in enumerate(lines):
            txt = font.render(l, True, (30, 30, 30))
            surface.blit(txt, (x + padding + 30, y + padding + 30 + i * 24))

    def get_current_node(player_pos, graph):
        closest_node = None
        min_dist = float("inf")

        for node_id, data in graph.nodes.items():
            dx = player_pos.x - data["x"]
            dy = player_pos.y - data["y"]
            dist = dx * dx + dy * dy

            if dist < min_dist:
                min_dist = dist
                closest_node = node_id

        return closest_node
    # ---------------- MAIN LOOP ----------------
    running = True
    while running:
        current_time_ms = pygame.time.get_ticks()
        current_time_sec = time.time()
        mouse_pos = pygame.mouse.get_pos()
        is_moving = False

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                end_time = time.time()
                time_taken = end_time - start_time
                stats_manager.update_after_game(
                    map_id=map_file,
                    mode=mode,
                    pet_name=current_pet_name,
                    player_won=False,
                    time_taken=time_taken
                )
                #pygame.quit()
                return
            if event.type == pygame.MOUSEBUTTONDOWN:
                if back_btn_rect.collidepoint(event.pos):
                    # Player quits -> count as a loss
                    end_time = time.time()
                    time_taken = end_time - start_time
                    stats_manager.update_after_game(
                        map_id=map_file,
                        mode=mode,
                        pet_name=current_pet_name,
                        player_won=False,   # LOSS
                        time_taken=time_taken
                    )
                    # Open win/lose screen with lose background
                    map_cfg = MAP_CONFIGS.get(map_file, DEFAULT_MAP)
                    from Gui.winlosemapnormal import win_lose_map_screen  # <-- import your screen
                    pygame.mixer.music.stop() 
                    result = win_lose_map_screen(
                        mode=mode,
                        map_file=map_file,
                        map_cfg=map_cfg,   
                        player_won=False,
                        pet_name=current_pet_name,
                        username=username
                    )
        
                    return result

                if view_btn_rect.collidepoint(mouse_pos) and not show_map_overlay:
                    show_map_overlay = True
                elif show_map_overlay and close_btn_rect.collidepoint(mouse_pos):
                    show_map_overlay = False


        # -------- MOVEMENT --------
        keys = pygame.key.get_pressed()
        move_vec = pygame.Vector2(0, 0)

        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            move_vec.x = -1
            facing_right = False
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            move_vec.x = 1
            facing_right = True
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            move_vec.y = -1
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            move_vec.y = 1

        if move_vec.length() > 0:
            next_pos = player_pos + move_vec.normalize() * speed
            blocked = False
            player_rect = pygame.Rect(next_pos.x - 25, next_pos.y - 25, 50, 50)  # player size 50x50
            for obs in obstacle_manager.obstacles:
                if player_rect.colliderect(obs.rect):
                    blocked = True
                    break
            if is_walkable(next_pos.x, next_pos.y) and not blocked:
                player_pos = next_pos
                is_moving = True



        # ------------------ UPDATE CURRENT NODE ------------------
        current_node = get_current_node(player_pos, graph)
        goal = graph.goal

        # ------------------ CHECK GOAL ------------------
        if current_node == goal:
            end_time = time.time()
            time_taken = end_time - start_time
            stats_manager.update_after_game(
                map_id=map_file,
                mode=mode,
                pet_name=current_pet_name,
                player_won=True,
                time_taken=time_taken
            )
            print("Goal reached! Stats updated.")
            running = False
            pygame.mixer.music.stop() 
            from Gui.winlosemapnormal import win_lose_map_screen
            map_cfg = MAP_CONFIGS.get(map_file, DEFAULT_MAP)
            result = win_lose_map_screen(
                mode=mode,
                map_file=map_file,
                map_cfg=map_cfg, 
                player_won=True,
                pet_name=current_pet_name,
                username=username
            )
            
            return result


        # ---- PET STATE ----
        pet_message = None
        if not is_moving:
            pet_message = PetRecommendations.next_step_recommendation(pet_ai, graph, current_node, goal)
        # pet_current is already the static pet image, no need to change it


        # -------- MUSIC & FLASH --------
        if is_moving:
            if music_loaded and not music_is_playing:
                pygame.mixer.music.unpause()
                music_is_playing = True
            if current_time_ms - last_color_change > 500:
                color_index = (color_index + 1) % len(FLASH_COLORS)
                current_bg_color = FLASH_COLORS[color_index]
                last_color_change = current_time_ms
        else:
            if music_loaded and music_is_playing:
                pygame.mixer.music.pause()
                music_is_playing = False
            current_bg_color = COLOR_ORIGINAL_BG

        # -------- CAMERA --------
        camera_pos.x = max(0, min(player_pos.x - view_w // 2, world_w - view_w))
        camera_pos.y = max(0, min(player_pos.y - view_h // 2, world_h - view_h))
        current_char_img = char_walking if is_moving else char_standing
        if not facing_right:
            current_char_img = pygame.transform.flip(current_char_img, True, False)

        # ------------------ OBSTACLE SPAWN & UPDATE ------------------
        obstacle_manager.update(player_pos, is_walkable_func=is_walkable)
        # ------------------ UPDATE CURRENT NODE ------------------
        current_node = get_current_node(player_pos, graph)
        goal = graph.goal
        # ---- PET STATE ----
        pet_message = None
        if not is_moving:
            pet_message = PetRecommendations.next_step_recommendation(pet_ai, graph, current_node, goal)

        # ------------------ RENDER ------------------
        main_screen.fill(current_bg_color)
        game_view.fill((0, 0, 0))
        game_view.blit(map_img, (-camera_pos.x, -camera_pos.y))
        game_view.blit(current_char_img, (player_pos.x - camera_pos.x - 50, player_pos.y - camera_pos.y - 50))

        # DRAW OBSTACLES
        obstacle_manager.draw(game_view, camera_pos)

        # BLIT GAME VIEW
        main_screen.blit(game_view, (view_x, view_y))
        pygame.draw.rect(main_screen, COLOR_VIEWPORT_BORDER, (view_x - 2, view_y - 2, view_w + 4, view_h + 4), 3)
        #main_screen.blit(coord_font.render(f"X: {int(player_pos.x)}", True, COLOR_TEXT_UI), (screen_width - 250, 150))
        #main_screen.blit(coord_font.render(f"Y: {int(player_pos.y)}", True, COLOR_TEXT_UI), (screen_width - 250, 200))
        
        btn_col = COLOR_BTN_HOVER if view_btn_rect.collidepoint(mouse_pos) else COLOR_BTN
        pygame.draw.rect(main_screen, btn_col, view_btn_rect, border_radius=10)
        main_screen.blit(font.render("VIEW MAP", True, (255, 255, 255)),
                         font.render("VIEW MAP", True, (255, 255, 255)).get_rect(center=view_btn_rect.center))
        
        # ---- UI ELEMENTS ----
        
        # View Map Button (TOP RIGHT)
        pygame.draw.rect(main_screen, COLOR_BTN, view_btn_rect, border_radius=8)
        view_text = font.render("View Map", True, COLOR_TEXT_UI)

        # ---- BACK BUTTON ----
        back_color = COLOR_BTN_HOVER if back_btn_rect.collidepoint(mouse_pos) else COLOR_BTN
        pygame.draw.rect(main_screen, back_color, back_btn_rect, border_radius=10)

        back_text = font.render("Quit", True, (255, 255, 255))
        main_screen.blit(
            view_text,
            (view_btn_rect.x + 30, view_btn_rect.y + 15)
        )
       # ---- MESSAGE BOX (ON TOP) ----
        box_x = screen_width - 420
        box_y = screen_height // 2 - 200
        if pet_message:
            draw_speech_box(
                main_screen,
                speech_box_img,
                pet_message,
                box_x,
                box_y
            )
        # ---- BACK BUTTON ----
        back_color = COLOR_BTN_HOVER if back_btn_rect.collidepoint(mouse_pos) else COLOR_BTN
        pygame.draw.rect(main_screen, back_color, back_btn_rect, border_radius=10)

        back_text = font.render("Quit", True, (255, 255, 255))
        main_screen.blit(
            back_text,
            back_text.get_rect(center=back_btn_rect.center)
        )
        
        # ---- PET (UNDER THE BOX) ----
        pet_x = box_x + speech_box_img.get_width() // 2 - pet_current.get_width() // 2
        pet_y = box_y + speech_box_img.get_height() + 10

        main_screen.blit(pet_current, (pet_x, pet_y))

        # -------- MAP OVERLAY --------
        if show_map_overlay:
            overlay_bg = pygame.Surface((screen_width, screen_height), pygame.SRCALPHA)
            overlay_bg.fill((0, 0, 0, 180))
            main_screen.blit(overlay_bg, (0, 0))

            pygame.draw.rect(main_screen, COLOR_MAP_BOX, overlay_rect, border_radius=15)
            pygame.draw.rect(main_screen, COLOR_MAP_BORDER, overlay_rect, 2, border_radius=15)

            map_pos = (overlay_x + 30, overlay_y + 70)
            main_screen.blit(overlay_map_img, map_pos)

            ratio_x = player_pos.x / world_w
            ratio_y = player_pos.y / world_h

            # DRAW PLAYER
            pygame.draw.circle(
                main_screen,
                COLOR_PLAYER_DOT,
                (
                    int(map_pos[0] + ratio_x * overlay_map_img.get_width()),
                    int(map_pos[1] + ratio_y * overlay_map_img.get_height())
                ),
                8
            )

            # --- DRAW OBSTACLES ---
            for obs in obstacle_manager.obstacles:
                obs_ratio_x = obs.x / world_w
                obs_ratio_y = obs.y / world_h
                pygame.draw.rect(
                    main_screen,
                    (255, 0, 0),  # Red color for obstacles
                    (
                        int(map_pos[0] + obs_ratio_x * overlay_map_img.get_width() - 5),
                        int(map_pos[1] + obs_ratio_y * overlay_map_img.get_height() - 5),
                        10, 10  # size of obstacle dot
                    )
                )

            pygame.draw.rect(
                main_screen,
                COLOR_CLOSE_X,
                close_btn_rect,
                border_radius=5
            )

            main_screen.blit(
                font.render("X", True, (255, 255, 255)),
                font.render("X", True, (255, 255, 255)).get_rect(
                    center=close_btn_rect.center
                )
            )


            
        # Update display
        pygame.display.flip()
        clock.tick(60)

    return
