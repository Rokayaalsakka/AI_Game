import pygame
import sys
import os

from Gui.PetsScreen import pet_selection_window
from Gui.PlayerStatsScreen import player_stats_screen

# ---------- MAP-BASED PLAYER SCREEN CONFIG ----------
PLAYER_SCREEN_CONFIG = {
    "maps/map.json": {
        "background": "PlayerScreen1Background.png"
    },
    "maps/map1.json": {
        "background": "weddingplayerbackground.png"
    }
}


def player_screen(username, map_file, mode="normal"):
    pygame.init()
    pygame.mixer.init()

    WIDTH, HEIGHT = 1200, 650
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Player Setup")
    clock = pygame.time.Clock()

    BTN_COLOR = (226, 90, 86)
    BTN_HOVER = (240, 110, 105)
    BTN_DISABLED = (120, 120, 120)
    BORDER_COLOR = (255, 255, 255)
    TEXT_COLOR = (255, 255, 255)

    # ---------- LOAD MAP CONFIG ----------
    
    map_cfg = PLAYER_SCREEN_CONFIG.get(
        map_file,
        PLAYER_SCREEN_CONFIG["maps/map.json"]
    )

    # ---------- BACKGROUND ----------
    bg = pygame.image.load(
        os.path.join("Gui", "Utilities", map_cfg["background"])
    ).convert_alpha()
    bg = pygame.transform.scale(bg, (WIDTH, HEIGHT))

    # ---------- FONT ----------
    font_path = os.path.join("Gui", "Utilities", "PressStart2P-Regular.ttf")
    font = pygame.font.Font(font_path, 20)
    small_font = pygame.font.Font(font_path, 14)

    # ---------- STATE ----------
    pet_name = None

    # ---------- BUTTONS ----------
    back_btn = pygame.Rect(40, 40, 120, 50)
    stats_btn = pygame.Rect(60, HEIGHT - 95, 260, 60)
    choose_pet_btn = pygame.Rect(WIDTH - 320, HEIGHT - 170, 260, 60)
    play_btn = pygame.Rect(WIDTH - 320, HEIGHT - 95, 260, 60)

    def draw_button(rect, text, enabled=True):
        mouse = pygame.mouse.get_pos()
        hovered = rect.collidepoint(mouse)

        if not enabled:
            color = BTN_DISABLED
        else:
            color = BTN_HOVER if hovered else BTN_COLOR

        pygame.draw.rect(screen, color, rect, border_radius=14)
        pygame.draw.rect(screen, BORDER_COLOR, rect, 3, border_radius=14)

        label = font.render(text, True, TEXT_COLOR)
        screen.blit(label, label.get_rect(center=rect.center))

    # ---------- LOOP ----------
    running = True
    while running:
        screen.blit(bg, (0, 0))

        draw_button(back_btn, "BACK")
        draw_button(stats_btn, "PLAYER STATS")
        draw_button(choose_pet_btn, "CHOOSE PET")
        draw_button(play_btn, "PLAY", pet_name is not None)

        if pet_name:
            info = small_font.render(f"Pet: {pet_name}", True, TEXT_COLOR)
        else:
            info = small_font.render("Select a pet to play", True, TEXT_COLOR)

        screen.blit(info, (WIDTH - 320, HEIGHT - 210))

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.MOUSEBUTTONDOWN:

                if back_btn.collidepoint(event.pos):
                    return "BACK"

                if stats_btn.collidepoint(event.pos):
                    player_stats_screen(username, map_file, mode)

                if choose_pet_btn.collidepoint(event.pos):
                    pet = pet_selection_window(username, mode, map_file)

                    if pet:
                        pet_name = pet

                if play_btn.collidepoint(event.pos) and pet_name:
                    return pet_name

        pygame.display.flip()
        clock.tick(60)
