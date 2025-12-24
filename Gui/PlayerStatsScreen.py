import pygame
import sys
import os
from stats.stats_manager import StatsManager

# ---------- MAP-BASED STATS SCREEN CONFIG ----------
PLAYER_SCREEN_CONFIG = {
    "maps/map.json": {
        "background": "PlayerScreen1Background.png",
        "text_color": (255, 215, 0),   # Yellow
        "row_gap": 70,
        "left_col_offset": -380,
        "right_col_offset": 120
    },
    "maps/map1.json": {
        "background": "weddingplayerbackground.png",
        "text_color": (220, 50, 50),   # Red
        "row_gap": 70,
        "left_col_offset": -420,
        "right_col_offset": 160
    },
    "maps/killermap1.png": {
        "background": "KillerBackgroundMap.png",
        "text_color": (220, 50, 50),  # Red
        "row_gap": 80,
        "left_col_offset": -400,
        "right_col_offset": 140,
        "dark_mode": True
    }

}


def player_stats_screen(username, map_file, mode):
    pygame.init()
    pygame.mixer.init()

    WIDTH, HEIGHT = 1200, 650
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Player Stats")
    clock = pygame.time.Clock()

    # ---------- BUTTON COLORS ----------
    if mode.lower() == "killer":
        BTN_COLOR = (200, 30, 30)        # Red
        BTN_HOVER = (255, 60, 60)        # Lighter red when hovered
    else:
        BTN_COLOR = (226, 90, 86)        # Default
        BTN_HOVER = (240, 110, 105)
    BORDER_COLOR = (255, 255, 255)
    BACK_TEXT_COLOR = (255, 255, 255)  # white

    # ---------- LOAD MAP CONFIG ----------
    map_cfg = PLAYER_SCREEN_CONFIG.get(
        map_file,
        PLAYER_SCREEN_CONFIG["maps/map.json"]
    )

    TEXT_COLOR = map_cfg.get("text_color", (255, 215, 0))
    row_gap = map_cfg.get("row_gap", 70)

    # 🔧 THESE CONTROL COLUMN DISTANCE (CHANGE FREELY)
    left_col_x = WIDTH // 2 + map_cfg.get("left_col_offset", -380)
    right_col_x = WIDTH // 2 + map_cfg.get("right_col_offset", 120)

    # ---------- BACKGROUND ----------
    bg = pygame.image.load(
        os.path.join("Gui", "Utilities", map_cfg["background"])
    ).convert_alpha()
    bg = pygame.transform.scale(bg, (WIDTH, HEIGHT))

    # ---------- FONT ----------
    font_path = os.path.join("Gui", "Utilities", "PressStart2P-Regular.ttf")
    font = pygame.font.Font(font_path, 20)
    small_font = pygame.font.Font(font_path, 14)
    killer_font = pygame.font.Font(font_path, 32)  # <-- BIGGER font for killer mode
    # ---------- LOAD STATS ----------
    stats = StatsManager(username)
    if "killer" not in mode.lower():
        player_stats = stats.get_player_stats(map_file, mode)

    # ---------- BUTTONS ----------
    back_btn = pygame.Rect(40, 40, 120, 50)

    def draw_button(rect, text):
        mouse = pygame.mouse.get_pos()
        hovered = rect.collidepoint(mouse)
        color = BTN_HOVER if hovered else BTN_COLOR

        pygame.draw.rect(screen, color, rect, border_radius=14)
        pygame.draw.rect(screen, BORDER_COLOR, rect, 3, border_radius=14)

        if text == "BACK":
            label = font.render(text, True, BACK_TEXT_COLOR)
        else:
            label = font.render(text, True, TEXT_COLOR)
        screen.blit(label, label.get_rect(center=rect.center))

    def stat_item(label, value, x, y, center=False, is_killer=False):
        used_font = killer_font if is_killer else small_font
        text = used_font.render(f"{label}: {value}", True, TEXT_COLOR)
        if center:
            screen.blit(text, text.get_rect(center=(x, y)))
        else:
            screen.blit(text, (x, y))


    # ---------- LOOP ----------
    running = True
    while running:
        screen.blit(bg, (0, 0))

        # ---------- BACK ----------
        draw_button(back_btn, "BACK")

        # ---------- STATS (2 COLUMNS × 3 ROWS) ----------
        start_y = 310
        if "killer" in mode.lower():
            start_y = 250
            center_x = WIDTH // 2
            killer_stats = stats.get_killer_stats()

            stat_item("Mode", mode.upper(), center_x, start_y, center=True, is_killer=True)
            stat_item("Games Won", killer_stats.get("wins", 0), center_x, start_y + row_gap, center=True, is_killer=True)
            stat_item("Games Lost", killer_stats.get("losses", 0), center_x, start_y + row_gap * 2, center=True, is_killer=True)


        else:
            # LEFT COLUMN
            stat_item("Mode", mode.upper(), left_col_x, start_y)
            stat_item("Games Played", player_stats["games_played"], left_col_x, start_y + row_gap)
            stat_item("Games Won", player_stats["games_won"], left_col_x, start_y + row_gap * 2)

            # RIGHT COLUMN
            stat_item("Games Lost", player_stats["games_lost"], right_col_x, start_y)

            best_time = (
                f"{player_stats['best_time']:.2f}s"
                if player_stats["best_time"]
                else "—"
            )
            best_opponent = player_stats["best_opponent"] or "—"

            stat_item("Best Time", best_time, right_col_x, start_y + row_gap)
            stat_item("Best Opponent", best_opponent, right_col_x, start_y + row_gap * 2)


        # ---------- EVENTS ----------
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.MOUSEBUTTONDOWN:
                if back_btn.collidepoint(event.pos):
                    return

        pygame.display.flip()
        clock.tick(60)
