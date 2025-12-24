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
from stats.stats_manager import StatsManager
from Obstacles.obstacle_manager import ObstacleManager

# --- PATH SETUP ---
GUI_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(GUI_DIR)

PET_IMAGES = {
    "BFS Pet": "1.png", "DFS Pet": "2.png", "A* Pet": "3.png",
    "Greedy Pet": "4.png", "IDA* Pet": "5.png", "UCS Pet": "6.png"
}

# ✅ MAP CONFIGURATIONS (Updated with music and assets)
MAP_CONFIGS = {
    "maps/map.json": {
        "map_image": "map.png",
        "standing": "standing.png",
        "walking": "walking.png",
        "music": "walking.mp3",  # Added music
        "spawn": (5815, 3803),
        "walkable_colors": {(76, 77, 77), (224, 217, 203)},
        "win_bg": "winningmap1.png",
        "lose_bg": "losingmap1.png"
    },
    "maps/map1.json": {
        "map_image": "WeddingMap.png",
        "standing": "weddingStanding.png",
        "walking": "weddingWalking.png",
        "music": "wedding.mp3",  # Added music
        "spawn": (3162, 3199),
        "walkable_colors": {(230, 210, 200), (200, 180, 170)},
        "win_bg": "winningmap2.png",
        "lose_bg": "losingmap2.png"
    }
}
DEFAULT_MAP_CFG = MAP_CONFIGS["maps/map.json"]

OBSTACLE_IMAGES = {
    "bees": pygame.image.load(os.path.join(GUI_DIR, "Utilities", "bees.png")),
    "car": pygame.image.load(os.path.join(GUI_DIR, "Utilities", "car.png")),
    "construction": pygame.image.load(os.path.join(GUI_DIR, "Utilities", "construction.png"))
}
for k in OBSTACLE_IMAGES:
    OBSTACLE_IMAGES[k] = pygame.transform.scale(OBSTACLE_IMAGES[k], (45, 45))

COLOR_ORIGINAL_BG = (23, 156, 255)
FLASH_COLORS = [(23, 156, 255), (255, 100, 100), (100, 255, 100), (200, 100, 255)]
COLOR_BTN = (226, 90, 86)

def start_race_mode(username, map_file, mode, pet_name):
    pygame.init()
    pygame.mixer.init()
    stats_manager = StatsManager(username)
    graph = Graph()
    graph.load_from_json(os.path.join(BASE_DIR, map_file))
    
    map_cfg = MAP_CONFIGS.get(map_file, DEFAULT_MAP_CFG)
    
    # AI Setup
    if pet_name == "BFS Pet": pet_ai = BFSPet(graph, None)
    elif pet_name == "DFS Pet": pet_ai = DFSPet(graph, None)
    elif pet_name == "A* Pet": pet_ai = AStarPet(graph, None, goal=graph.goal)
    elif pet_name == "Greedy Pet": pet_ai = GreedyPet(graph, None, goal=graph.goal)
    elif pet_name == "IDA* Pet": pet_ai = IDAStarPet(graph, None, goal=graph.goal)
    else: pet_ai = UCSPet(graph, None)

    screen_w, screen_h = 1200, 650
    screen = pygame.display.set_mode((screen_w, screen_h))
    
    # Load Map & Character Assets
    raw_map_img = pygame.image.load(os.path.join(GUI_DIR, 'Utilities', map_cfg["map_image"])).convert()
    map_scaled = pygame.transform.smoothscale(raw_map_img, (screen_w, screen_h))
    
    char_stand = pygame.transform.scale(pygame.image.load(os.path.join(GUI_DIR, 'Utilities', map_cfg["standing"])).convert_alpha(), (45, 45))
    char_walk = pygame.transform.scale(pygame.image.load(os.path.join(GUI_DIR, 'Utilities', map_cfg["walking"])).convert_alpha(), (45, 45))
    pet_icon = pygame.transform.scale(pygame.image.load(os.path.join(GUI_DIR, "Utilities", PET_IMAGES[pet_name])).convert_alpha(), (50, 50))

    # ✅ MUSIC INITIALIZATION
    music_loaded = False
    music_path = os.path.join(GUI_DIR, "Utilities", map_cfg["music"])
    if os.path.exists(music_path):
        pygame.mixer.music.load(music_path)
        pygame.mixer.music.set_volume(0.5)
        pygame.mixer.music.play(-1)
        pygame.mixer.music.pause()
        music_loaded = True
    music_is_playing = False

    world_w, world_h = raw_map_img.get_size()
    scale_x, scale_y = screen_w / world_w, screen_h / world_h

    player_pos = pygame.Vector2(*map_cfg["spawn"])
    obstacle_manager = ObstacleManager(graph, player_pos, graph.goal, OBSTACLE_IMAGES)
    
    pet_world_pos = pygame.Vector2(graph.nodes[graph.start]['x'], graph.nodes[graph.start]['y'])
    pet_target_node = graph.start
    
    def is_walkable(x, y):
        if x < 0 or y < 0 or x >= world_w or y >= world_h:
            return False
        r, g, b = raw_map_img.get_at((int(x), int(y)))[:3]
        if (r, g, b) in map_cfg["walkable_colors"]:
            return True
        return (abs(r - g) <= 18 and abs(r - b) <= 18) or (r + g + b) / 3 > 180

    def get_screen_coords(world_x, world_y):
        return (int(world_x * scale_x), int(world_y * scale_y))

    running = True
    clock = pygame.time.Clock()
    start_time = time.time()
    last_color_change = 0
    color_index = 0
    current_bg_color = COLOR_ORIGINAL_BG

    while running:
        dt = clock.tick(60) / 1000.0
        current_ticks = pygame.time.get_ticks()
        is_moving = False

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.mixer.music.stop()
                return "BACK"
            if event.type == pygame.MOUSEBUTTONDOWN:
                if pygame.Rect(20, 580, 120, 50).collidepoint(event.pos):
                    pygame.mixer.music.stop()
                    from Gui.winlosemapnormal import win_lose_map_screen
                    return win_lose_map_screen(mode, map_file, map_cfg, False, pet_name, username)

        # Player Movement
        keys = pygame.key.get_pressed()
        move_vec = pygame.Vector2(0, 0)
        if keys[pygame.K_LEFT] or keys[pygame.K_a]: move_vec.x = -1
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]: move_vec.x = 1
        if keys[pygame.K_UP] or keys[pygame.K_w]: move_vec.y = -1
        if keys[pygame.K_DOWN] or keys[pygame.K_s]: move_vec.y = 1

        if move_vec.length() > 0:
            next_pos = player_pos + move_vec.normalize() * 8.0
            blocked = False
            player_rect = pygame.Rect(next_pos.x - 25, next_pos.y - 25, 50, 50)
            for obs in obstacle_manager.obstacles:
                if player_rect.colliderect(obs.rect):
                    blocked = True
                    break

            if is_walkable(next_pos.x, next_pos.y) and not blocked:
                player_pos = next_pos
                is_moving = True

        # ✅ MUSIC & BACKGROUND FLASH LOGIC
        if is_moving:
            if music_loaded and not music_is_playing:
                pygame.mixer.music.unpause()
                music_is_playing = True
            if current_ticks - last_color_change > 500:
                color_index = (color_index + 1) % len(FLASH_COLORS)
                current_bg_color = FLASH_COLORS[color_index]
                last_color_change = current_ticks
        else:
            if music_loaded and music_is_playing:
                pygame.mixer.music.pause()
                music_is_playing = False
            current_bg_color = COLOR_ORIGINAL_BG

        # Pet AI Movement
        target_vec = pygame.Vector2(graph.nodes[pet_target_node]['x'], graph.nodes[pet_target_node]['y'])
        if pet_world_pos.distance_to(target_vec) < 5:
            next_node = pet_ai.suggest_next(pet_target_node, graph.goal)
            if next_node: pet_target_node = next_node
        else:
            pet_world_pos += (target_vec - pet_world_pos).normalize() * (7.0 * 60 * dt)

        # Win/Lose Triggers
        goal_coords = pygame.Vector2(graph.nodes[graph.goal]['x'], graph.nodes[graph.goal]['y'])
        if player_pos.distance_to(goal_coords) < 70:
            stats_manager.update_after_game(map_file, mode, pet_name, True, time.time()-start_time)
            pygame.mixer.music.stop()
            from Gui.winlosemapnormal import win_lose_map_screen
            return win_lose_map_screen(mode, map_file, map_cfg, True, pet_name, username)
        elif pet_world_pos.distance_to(goal_coords) < 30:
            stats_manager.update_after_game(map_file, mode, pet_name, False, time.time()-start_time)
            pygame.mixer.music.stop()
            from Gui.winlosemapnormal import win_lose_map_screen
            return win_lose_map_screen(mode, map_file, map_cfg, False, pet_name, username)

        obstacle_manager.update(player_pos,is_walkable_func=is_walkable)

        # Render
        screen.fill(current_bg_color)
        screen.blit(map_scaled, (0, 0))

        for obs in obstacle_manager.obstacles:
            ox, oy = get_screen_coords(obs.x, obs.y)
            screen.blit(obs.image, (ox - 22, oy - 22))

        px, py = get_screen_coords(player_pos.x, player_pos.y)
        bx, by = get_screen_coords(pet_world_pos.x, pet_world_pos.y)
        screen.blit(char_walk if is_moving else char_stand, (px-22, py-22))
        screen.blit(pet_icon, (bx-25, by-25))

        back_rect = pygame.Rect(20, 580, 120, 50)
        pygame.draw.rect(screen, COLOR_BTN, back_rect, border_radius=10)
        btn_txt = pygame.font.SysFont("Arial", 22, bold=True).render("QUIT", True, (255, 255, 255))
        screen.blit(btn_txt, btn_txt.get_rect(center=back_rect.center))

        pygame.display.flip()

    return "BACK"