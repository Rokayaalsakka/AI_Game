import pygame
import os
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

# 1. PATH SETUP (Adjusted to look in the root folder)
SCRIPT_DIR = os.path.dirname(__file__)
BASE_DIR = os.path.dirname(SCRIPT_DIR) # Goes up to 'Som3a Wal Asdeka2 Gui'

# 1. Get the directory where gui.py sits (.../gui/)
GUI_DIR = os.path.dirname(os.path.abspath(__file__))

# 2. Join that with the Utilities folder
MAP_PATH   = os.path.join(GUI_DIR, 'Utilities', 'map.png')
STAND_PATH = os.path.join(GUI_DIR, 'Utilities', 'standing.png')
WALK_PATH  = os.path.join(GUI_DIR, 'Utilities', 'walking.png')
MUSIC_PATH = os.path.join(GUI_DIR, 'Utilities', 'walking.mp3')
SPEECH_BOX_PATH = os.path.join(GUI_DIR, 'Utilities', 'MessageBox.png')

PET_IMAGES = {
    "BFS Pet": "BFS2.png",
    "DFS Pet": "DFS2.png",
    "A* Pet": "Astar2.png",
    "Greedy Pet": "Greedy2.png",
    "IDA* Pet": "IDA2.png",
    "UCS Pet": "UCS2.png"
}


# 2. COLOR PALETTE & CONFIG
COLOR_ORIGINAL_BG     = (23, 156, 255)
COLOR_BTN             = (226, 90, 86)
COLOR_BTN_HOVER       = (240, 110, 105)
COLOR_VIEWPORT_BORDER = (255, 255, 255)
COLOR_MAP_BOX         = (40, 40, 60)
COLOR_MAP_BORDER      = (255, 255, 255)
COLOR_PLAYER_DOT      = (255, 255, 0)
COLOR_CLOSE_X         = (50, 50, 50)
COLOR_TEXT_UI         = (255, 255, 255)

FLASH_COLORS = [(23, 156, 255), (255, 100, 100), (100, 255, 100), (200, 100, 255)]

# WALKABLE ROAD COLORS (RGB)
WALKABLE_COLORS = {
    (76, 77, 77),     # #4c4d4d
    (224, 217, 203)   # #e0d9cb
}


def start_game(username, map_file, mode, pet_name):
    
    pygame.init()
    pygame.mixer.init()
    stats_manager = StatsManager(username)
    graph = Graph()
    map_path = os.path.join(BASE_DIR, map_file)
    graph.load_from_json(map_path)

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
    pygame.display.set_caption("Som3a Wal Asdeka2 - Party Background")
    clock = pygame.time.Clock()

    font = pygame.font.SysFont("Arial", 24, bold=True)
    coord_font = pygame.font.SysFont("Courier New", 30, bold=True)

    # ---------------- VIEWPORT ----------------
    view_w, view_h = 600, 500
    view_x, view_y = 50, (screen_height - view_h) // 2
    game_view = pygame.Surface((view_w, view_h))

    overlay_w, overlay_h = 1000, 550
    overlay_x, overlay_y = (screen_width - overlay_w) // 2, (screen_height - overlay_h) // 2
    overlay_rect = pygame.Rect(overlay_x, overlay_y, overlay_w, overlay_h)

    view_btn_rect = pygame.Rect(screen_width - 250, 20, 220, 60)
    close_btn_rect = pygame.Rect(overlay_x + overlay_w - 50, overlay_y + 10, 40, 40)
    speech_box_img = pygame.image.load(SPEECH_BOX_PATH).convert_alpha()
    speech_box_img = pygame.transform.scale(speech_box_img, (350,200))
    back_btn_rect = pygame.Rect(20, screen_height - 60, 120, 50)

    # ---------------- ASSETS ----------------
    zoom_factor = 1

    img = pygame.image.load(MAP_PATH).convert()
    map_img = pygame.transform.scale(
        img,
        (int(img.get_width() * zoom_factor), int(img.get_height() * zoom_factor))
    )
    overlay_map_img = pygame.transform.scale(img, (overlay_w - 60, overlay_h - 100))

    def load_char_img(path):
        img = pygame.image.load(path).convert_alpha()
        return pygame.transform.scale(img, (100, 100))

    char_standing = load_char_img(STAND_PATH)
    char_walking = load_char_img(WALK_PATH)

    world_w, world_h = map_img.get_size()

    def load_pet_img(path):
        img = pygame.image.load(path).convert_alpha()
        return pygame.transform.scale(img, (200, 200))
    pet_img_path = os.path.join(GUI_DIR, "Utilities", PET_IMAGES[pet_name])
    pet_current = load_pet_img(pet_img_path)


    def is_walkable(world_x, world_y):
        map_x = int(world_x / zoom_factor)
        map_y = int(world_y / zoom_factor)

        if map_x < 0 or map_y < 0 or map_x >= img.get_width() or map_y >= img.get_height():
            return False

        r, g, b = img.get_at((map_x, map_y))[:3]

        gray_tolerance = 18
        if abs(r - g) <= gray_tolerance and abs(r - b) <= gray_tolerance:
            return True

        brightness = (r + g + b) / 3
        if brightness > 180:
            return True

        return False

    # ---------------- MUSIC ----------------
    music_loaded = False
    if os.path.exists(MUSIC_PATH):
        pygame.mixer.music.load(MUSIC_PATH)
        pygame.mixer.music.set_volume(0.5)
        pygame.mixer.music.play(-1)
        pygame.mixer.music.pause()
        music_loaded = True

    # ---------------- STATE ----------------
    player_pos = pygame.Vector2(5815,3803)
    camera_pos = pygame.Vector2(0, 0)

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
        current_time = pygame.time.get_ticks()
        mouse_pos = pygame.mouse.get_pos()
        is_moving = False

        for event in pygame.event.get():    
            if event.type == pygame.QUIT:
                # Player quits -> count as a loss
                end_time = time.time()
                time_taken = end_time - start_time
                stats_manager.update_after_game(
                    map_id=map_file,
                    mode=mode,
                    pet_name=current_pet_name,
                    player_won=False,
                    time_taken=time_taken
                )
                pygame.quit()
                return
            if event.type == pygame.MOUSEBUTTONDOWN:
                if back_btn_rect.collidepoint(event.pos):
                    return "BACK" # Return a value to the caller function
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
            if is_walkable(next_pos.x, next_pos.y):
                player_pos = next_pos
                is_moving = True
        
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
            running = False   # exit loop after updating stats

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
            if current_time - last_color_change > 500:
                color_index = (color_index + 1) % len(FLASH_COLORS)
                current_bg_color = FLASH_COLORS[color_index]
                last_color_change = current_time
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

        # -------- RENDER --------
        main_screen.fill(current_bg_color)
        game_view.fill((0, 0, 0))
        game_view.blit(map_img, (-camera_pos.x, -camera_pos.y))
        game_view.blit(
            current_char_img,
            (player_pos.x - camera_pos.x - 50, player_pos.y - camera_pos.y - 50)
        )

        main_screen.blit(game_view, (view_x, view_y))
        pygame.draw.rect(
            main_screen,
            COLOR_VIEWPORT_BORDER,
            (view_x - 2, view_y - 2, view_w + 4, view_h + 4),
            3
        )

        main_screen.blit(coord_font.render(f"X: {int(player_pos.x)}", True, COLOR_TEXT_UI), (screen_width - 250, 150))
        main_screen.blit(coord_font.render(f"Y: {int(player_pos.y)}", True, COLOR_TEXT_UI), (screen_width - 250, 200))

        btn_col = COLOR_BTN_HOVER if view_btn_rect.collidepoint(mouse_pos) else COLOR_BTN
        pygame.draw.rect(main_screen, btn_col, view_btn_rect, border_radius=10)
        main_screen.blit(font.render("VIEW MAP", True, (255, 255, 255)),
                         font.render("VIEW MAP", True, (255, 255, 255)).get_rect(center=view_btn_rect.center))

        # ---- BACK BUTTON ----
        back_color = COLOR_BTN_HOVER if back_btn_rect.collidepoint(mouse_pos) else COLOR_BTN
        pygame.draw.rect(main_screen, back_color, back_btn_rect, border_radius=10)

        back_text = font.render("BACK", True, (255, 255, 255))
        main_screen.blit(
            back_text,
            back_text.get_rect(center=back_btn_rect.center)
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

            pygame.draw.circle(
                main_screen,
                COLOR_PLAYER_DOT,
                (
                    int(map_pos[0] + ratio_x * overlay_map_img.get_width()),
                    int(map_pos[1] + ratio_y * overlay_map_img.get_height())
                ),
                8
            )

            pygame.draw.rect(main_screen, COLOR_CLOSE_X, close_btn_rect, border_radius=5)
            main_screen.blit(font.render("X", True, (255, 255, 255)),
                             font.render("X", True, (255, 255, 255)).get_rect(center=close_btn_rect.center))

        pygame.display.flip()
        clock.tick(60)

    return
