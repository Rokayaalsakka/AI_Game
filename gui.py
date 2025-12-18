import pygame
import os

# 1. INITIALIZE & PATH SETUP
pygame.init()
pygame.mixer.init()

SCRIPT_DIR = os.path.dirname(__file__)
MAP_PATH = os.path.join(SCRIPT_DIR, 'map.png')
STAND_PATH = os.path.join(SCRIPT_DIR, 'standing.png')
WALK_PATH = os.path.join(SCRIPT_DIR, 'walking.png')
MUSIC_PATH = os.path.join(SCRIPT_DIR, 'walking.mp3') 

# ---------------------------------------------------------
# MUSIC INITIAL LOAD
# ---------------------------------------------------------
music_loaded = False
if os.path.exists(MUSIC_PATH):
    pygame.mixer.music.load(MUSIC_PATH)
    pygame.mixer.music.set_volume(0.5)
    pygame.mixer.music.play(-1)
    pygame.mixer.music.pause()
    music_loaded = True

# ---------------------------------------------------------
# COLOR PALETTE & FLASH CONFIG
# ---------------------------------------------------------
COLOR_ORIGINAL_BG     = (23, 156, 255)    # Your #179cff
COLOR_BTN             = (226, 90, 86)     
COLOR_BTN_HOVER       = (240, 110, 105)   
COLOR_VIEWPORT_BORDER = (255, 255, 255)   
COLOR_MAP_BOX         = (40, 40, 60)      
COLOR_MAP_BORDER      = (255, 255, 255)   
COLOR_PLAYER_DOT      = (255, 255, 0)     
COLOR_CLOSE_X         = (50, 50, 50)
COLOR_TEXT_UI         = (255, 255, 255)

# Add colors you want the background to cycle through here!
FLASH_COLORS = [
    (23, 156, 255),  # Original Blue
    (255, 100, 100), # Soft Red
    (100, 255, 100), # Soft Green
    (200, 100, 255)  # Purple
]
current_bg_color = COLOR_ORIGINAL_BG
last_color_change = 0
color_index = 0
# ---------------------------------------------------------

# 2. WINDOW CONFIGURATION
screen_width, screen_height = 1200, 650
main_screen = pygame.display.set_mode((screen_width, screen_height))
pygame.display.set_caption("Som3a Wal Asdeka2 - Party Background")
clock = pygame.time.Clock()

font = pygame.font.SysFont("Arial", 24, bold=True)
coord_font = pygame.font.SysFont("Courier New", 30, bold=True)

# 3. VIEWPORT CONFIGURATION
view_w, view_h = 600, 500
view_x, view_y = 50, (screen_height - view_h) // 2
game_view = pygame.Surface((view_w, view_h))

# 4. OVERLAY CONFIGURATION
overlay_w, overlay_h = 1000, 550
overlay_x, overlay_y = (screen_width - overlay_w) // 2, (screen_height - overlay_h) // 2
overlay_rect = pygame.Rect(overlay_x, overlay_y, overlay_w, overlay_h)
show_map_overlay = False

# 5. BUTTONS
view_btn_rect = pygame.Rect(screen_width - 250, 20, 220, 60)
close_btn_rect = pygame.Rect(overlay_x + overlay_w - 50, overlay_y + 10, 40, 40)

# 6. LOAD ASSETS
zoom_factor = 2.0 
if os.path.exists(MAP_PATH):
    img = pygame.image.load(MAP_PATH).convert()
    map_img = pygame.transform.scale(img, (int(img.get_width()*zoom_factor), int(img.get_height()*zoom_factor)))
    overlay_map_img = pygame.transform.scale(img, (overlay_w - 60, overlay_h - 100))
else:
    map_img = pygame.Surface((2000, 2000))
    overlay_map_img = pygame.Surface((overlay_w - 60, overlay_h - 100))

def load_char_img(path):
    if os.path.exists(path):
        img = pygame.image.load(path).convert_alpha()
        return pygame.transform.scale(img, (100, 100))
    return pygame.Surface((100, 100), pygame.SRCALPHA)

char_standing = load_char_img(STAND_PATH)
char_walking = load_char_img(WALK_PATH)
world_w, world_h = map_img.get_size()

# 7. STATE
player_pos = pygame.Vector2(world_w // 2, world_h // 2)
camera_pos = pygame.Vector2(0, 0)
speed = 5 
facing_right = True
music_is_playing = False

# 8. MAIN LOOP
running = True
while running:
    current_time = pygame.time.get_ticks() # Get current time in ms
    mouse_pos = pygame.mouse.get_pos()
    is_moving = False 
    
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.MOUSEBUTTONDOWN:
            if view_btn_rect.collidepoint(mouse_pos) and not show_map_overlay:
                show_map_overlay = True
            elif show_map_overlay and close_btn_rect.collidepoint(mouse_pos):
                show_map_overlay = False

    # A. Movement Logic
    keys = pygame.key.get_pressed()
    move_vec = pygame.Vector2(0, 0)
    if keys[pygame.K_LEFT] or keys[pygame.K_a]:
        move_vec.x = -1
        facing_right = False
    if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
        move_vec.x = 1
        facing_right = True
    if keys[pygame.K_UP] or keys[pygame.K_w]: move_vec.y = -1
    if keys[pygame.K_DOWN] or keys[pygame.K_s]: move_vec.y = 1
        
    if move_vec.length() > 0:
        player_pos += move_vec.normalize() * speed
        is_moving = True

    # ---------------------------------------------------------
    # MUSIC & BACKGROUND COLOR LOGIC
    # ---------------------------------------------------------
    if is_moving:
        # Music logic
        if music_loaded and not music_is_playing:
            pygame.mixer.music.unpause()
            music_is_playing = True
        
        # Color Flash logic (Every 500ms / 0.5s)
        if current_time - last_color_change > 500:
            color_index = (color_index + 1) % len(FLASH_COLORS)
            current_bg_color = FLASH_COLORS[color_index]
            last_color_change = current_time
    else:
        # Stop music and reset background when not moving
        if music_loaded and music_is_playing:
            pygame.mixer.music.pause()
            music_is_playing = False
        current_bg_color = COLOR_ORIGINAL_BG

    # B. Animation & Camera
    current_char_img = char_walking if is_moving else char_standing
    if not facing_right:
        current_char_img = pygame.transform.flip(current_char_img, True, False)

    camera_pos.x = max(0, min(player_pos.x - view_w//2, world_w - view_w))
    camera_pos.y = max(0, min(player_pos.y - view_h//2, world_h - view_h))

    # C. RENDERING
    main_screen.fill(current_bg_color) 
    
    # 1. Gameplay Viewport
    game_view.fill((0, 0, 0))
    game_view.blit(map_img, (-camera_pos.x, -camera_pos.y))
    game_view.blit(current_char_img, (player_pos.x - camera_pos.x - 50, player_pos.y - camera_pos.y - 50))
    main_screen.blit(game_view, (view_x, view_y))
    pygame.draw.rect(main_screen, COLOR_VIEWPORT_BORDER, (view_x - 2, view_y - 2, view_w + 4, view_h + 4), 3)

    # 2. COORDINATE DISPLAY
    pos_x_text = coord_font.render(f"X: {int(player_pos.x)}", True, COLOR_TEXT_UI)
    pos_y_text = coord_font.render(f"Y: {int(player_pos.y)}", True, COLOR_TEXT_UI)
    main_screen.blit(pos_x_text, (screen_width - 250, 150))
    main_screen.blit(pos_y_text, (screen_width - 250, 200))

    # 3. View Map Button
    btn_col = COLOR_BTN_HOVER if view_btn_rect.collidepoint(mouse_pos) else COLOR_BTN
    pygame.draw.rect(main_screen, btn_col, view_btn_rect, border_radius=10)
    btn_txt = font.render("VIEW MAP", True, (255, 255, 255))
    main_screen.blit(btn_txt, btn_txt.get_rect(center=view_btn_rect.center))

    # 4. Map Overlay
    if show_map_overlay:
        overlay_bg = pygame.Surface((screen_width, screen_height), pygame.SRCALPHA)
        overlay_bg.fill((0, 0, 0, 180)) 
        main_screen.blit(overlay_bg, (0,0))
        
        pygame.draw.rect(main_screen, COLOR_MAP_BOX, overlay_rect, border_radius=15)
        pygame.draw.rect(main_screen, COLOR_MAP_BORDER, overlay_rect, 2, border_radius=15)
        
        map_display_pos = (overlay_x + 30, overlay_y + 70)
        main_screen.blit(overlay_map_img, map_display_pos)
        
        ratio_x = player_pos.x / world_w
        ratio_y = player_pos.y / world_h
        marker_x = map_display_pos[0] + (ratio_x * overlay_map_img.get_width())
        marker_y = map_display_pos[1] + (ratio_y * overlay_map_img.get_height())
        
        pygame.draw.circle(main_screen, COLOR_PLAYER_DOT, (int(marker_x), int(marker_y)), 8)
        pygame.draw.circle(main_screen, (255, 255, 255), (int(marker_x), int(marker_y)), 9, 2)

        pygame.draw.rect(main_screen, COLOR_CLOSE_X, close_btn_rect, border_radius=5)
        x_text = font.render("X", True, (255, 255, 255))
        main_screen.blit(x_text, x_text.get_rect(center=close_btn_rect.center))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()