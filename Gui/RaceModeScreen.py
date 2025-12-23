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

# --- PATH SETUP ---
GUI_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(GUI_DIR)
MAP_PATH   = os.path.join(GUI_DIR, 'Utilities', 'map.png')
STAND_PATH = os.path.join(GUI_DIR, 'Utilities', 'standing.png')
WALK_PATH  = os.path.join(GUI_DIR, 'Utilities', 'walking.png')
MUSIC_PATH = os.path.join(GUI_DIR, 'Utilities', 'walking.mp3')

PET_IMAGES = {
    "BFS Pet": "BFS2.png", "DFS Pet": "DFS2.png", "A* Pet": "Astar2.png",
    "Greedy Pet": "Greedy2.png", "IDA* Pet": "IDA2.png", "UCS Pet": "UCS2.png"
}

# --- CONFIG ---
COLOR_ORIGINAL_BG = (23, 156, 255)
FLASH_COLORS = [(23, 156, 255), (255, 100, 100), (100, 255, 100), (200, 100, 255)]
COLOR_BTN = (226, 90, 86)

def start_race_mode(username, map_file, mode, pet_name):
    pygame.init()
    pygame.mixer.init()
    stats_manager = StatsManager(username)
    graph = Graph()
    graph.load_from_json(os.path.join(BASE_DIR, map_file))
    
    # Initialize Bot AI
    if pet_name == "BFS Pet": pet_ai = BFSPet(graph, None)
    elif pet_name == "DFS Pet": pet_ai = DFSPet(graph, None)
    elif pet_name == "A* Pet": pet_ai = AStarPet(graph, None, goal=graph.goal)
    elif pet_name == "Greedy Pet": pet_ai = GreedyPet(graph, None, goal=graph.goal)
    elif pet_name == "IDA* Pet": pet_ai = IDAStarPet(graph, None, goal=graph.goal)
    else: pet_ai = UCSPet(graph, None)

    # --- FULL SCREEN DIMENSIONS ---
    screen_w, screen_h = 1200, 650
    screen = pygame.display.set_mode((screen_w, screen_h))
    
    # Map fills almost entire screen (leaving small margin for Back button)
    view_w, view_h = screen_w, screen_h
    view_x, view_y = 0 ,0
    
    raw_map_img = pygame.image.load(MAP_PATH).convert()
    map_scaled = pygame.transform.smoothscale(raw_map_img, (view_w, view_h))
    
    char_stand = pygame.transform.scale(pygame.image.load(STAND_PATH).convert_alpha(), (45, 45))
    char_walk = pygame.transform.scale(pygame.image.load(WALK_PATH).convert_alpha(), (45, 45))
    pet_raw = pygame.image.load(os.path.join(GUI_DIR, "Utilities", PET_IMAGES[pet_name])).convert_alpha()
    pet_icon = pygame.transform.scale(pet_raw, (50, 50))

    # --- MUSIC ---
    music_loaded = False
    if os.path.exists(MUSIC_PATH):
        pygame.mixer.music.load(MUSIC_PATH)
        pygame.mixer.music.play(-1)
        pygame.mixer.music.pause()
        music_loaded = True

    # --- STATE & SCALING ---
    world_w, world_h = raw_map_img.get_size()
    scale_x, scale_y = view_w / world_w, view_h / world_h

    player_pos = pygame.Vector2(5815, 3803)
    
    # Smooth Pet Movement State
    pet_world_pos = pygame.Vector2(graph.nodes[graph.start]['x'], graph.nodes[graph.start]['y'])
    pet_current_node = graph.start
    pet_target_node = graph.start
    pet_move_speed = 7.0  
    
    current_bg_color = COLOR_ORIGINAL_BG
    last_color_change = 0
    color_index = 0
    music_is_playing = False
    winner = None
    start_time = time.time()

    def is_walkable(pos):
        if pos.x < 0 or pos.y < 0 or pos.x >= world_w or pos.y >= world_h: return False
        r, g, b = raw_map_img.get_at((int(pos.x), int(pos.y)))[:3]
        return (abs(r - g) <= 18 and abs(r - b) <= 18) or (r + g + b) / 3 > 180

    def get_screen_coords(world_x, world_y):
        return (int(world_x * scale_x) + view_x, int(world_y * scale_y) + view_y)

    running = True
    clock = pygame.time.Clock()

    while running:
        dt = clock.tick(60) / 1000.0 # Delta time in seconds
        current_ticks = pygame.time.get_ticks()
        is_moving = False

        for event in pygame.event.get():
            if event.type == pygame.QUIT: running = False
            if event.type == pygame.MOUSEBUTTONDOWN:
                if pygame.Rect(20, 580, 120, 50).collidepoint(event.pos): return "BACK"

        if not winner:
            # --- PLAYER MOVEMENT (Speed = 8) ---
            keys = pygame.key.get_pressed()
            move_vec = pygame.Vector2(0, 0)
            if keys[pygame.K_LEFT] or keys[pygame.K_a]: move_vec.x = -1
            if keys[pygame.K_RIGHT] or keys[pygame.K_d]: move_vec.x = 1
            if keys[pygame.K_UP] or keys[pygame.K_w]: move_vec.y = -1
            if keys[pygame.K_DOWN] or keys[pygame.K_s]: move_vec.y = 1

            if move_vec.length() > 0:
                next_pos = player_pos + move_vec.normalize() * 8.0 # Static speed 8
                if is_walkable(next_pos):
                    player_pos = next_pos
                    is_moving = True

            # --- SMOOTH PET MOVEMENT ---
            target_data = graph.nodes[pet_target_node]
            target_vec = pygame.Vector2(target_data['x'], target_data['y'])
            
            # If pet reached its current target node, get the next one from AI
            if pet_world_pos.distance_to(target_vec) < 5:
                pet_current_node = pet_target_node
                next_node = pet_ai.suggest_next(pet_current_node, graph.goal)
                if next_node:
                    pet_target_node = next_node
            else:
                # Move smoothly toward target_vec
                direction = (target_vec - pet_world_pos).normalize()
                pet_world_pos += direction * (pet_move_speed * 60 * dt)

            # --- WIN CHECK ---
            goal_coords = pygame.Vector2(graph.nodes[graph.goal]['x'], graph.nodes[graph.goal]['y'])
            if player_pos.distance_to(goal_coords) < 70:
                winner = "YOU WON!"
                stats_manager.update_after_game(map_file, mode, pet_name, True, time.time()-start_time)
            elif pet_world_pos.distance_to(goal_coords) < 30:
                winner = f"{pet_name} WON!"
                stats_manager.update_after_game(map_file, mode, pet_name, False, time.time()-start_time)

        # --- BACKGROUND & MUSIC ---
        if is_moving and not winner:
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

        # --- RENDERING ---
        screen.fill(current_bg_color)
        
        # Draw Map
        pygame.draw.rect(screen, (255, 255, 255), (view_x-2, view_y-2, view_w+4, view_h+4), 2)
        screen.blit(map_scaled, (view_x, view_y))

        # Goal Icon
        gx, gy = get_screen_coords(goal_coords.x, goal_coords.y)
        pygame.draw.circle(screen, (255, 50, 50), (gx, gy), 15)

        # Draw Racers
        px, py = get_screen_coords(player_pos.x, player_pos.y)
        bx, by = get_screen_coords(pet_world_pos.x, pet_world_pos.y)
        
        screen.blit(char_walk if is_moving else char_stand, (px-22, py-22))
        screen.blit(pet_icon, (bx-25, by-25))

        # Winner Overlay
        if winner:
            overlay = pygame.Surface((screen_w, screen_h), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 150))
            screen.blit(overlay, (0, 0))
            win_f = pygame.font.SysFont("Arial", 60, bold=True).render(winner, True, (255, 255, 255))
            screen.blit(win_f, win_f.get_rect(center=(screen_w//2, screen_h//2)))

        # Back Button
        back_rect = pygame.Rect(20, 580, 120, 50)
        pygame.draw.rect(screen, COLOR_BTN, back_rect, border_radius=10)
        btn_txt = pygame.font.SysFont("Arial", 22, bold=True).render("BACK", True, (255, 255, 255))
        screen.blit(btn_txt, btn_txt.get_rect(center=back_rect.center))

        pygame.display.flip()

    return "BACK"