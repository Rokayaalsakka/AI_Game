import pygame
import os
import math

def win_loss_screen(result, map_file=None, player_id=1):
    """
    result: "win" or "lose"
    map_file: e.g. "maps/killerMap1.json" or "maps/killerMap2.json"
    player_id: 1 or 2
    """
    pygame.init()

    WIDTH, HEIGHT = 1200, 650
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Game Result")
    clock = pygame.time.Clock()

    FONT_PATH = os.path.join("Gui", "Utilities", "PressStart2P-Regular.ttf")

    # ---------------- MAP TYPE DETECTION ----------------
    map_key = "haunted"   # default
    if "KillerMap1" in map_file:
        map_key = "haunted"
    elif "KillerMap2" in map_file:
        map_key = "zombie"

    # ---------------- BACKGROUND PICKING ----------------
    # Put your actual filenames here (make them exist in Gui/Utilities/)
    BG_TABLE = {
        ("win",  "haunted", 1): "victory.png",
        ("win",  "haunted", 2): "victory_girl.png",
        ("lose", "haunted", 1): "loss.png",
        ("lose", "haunted", 2): "loss_girl.png",

        ("win",  "zombie", 1):  "victory.png",
        ("win",  "zombie", 2):  "victory_girl.png",
        ("lose", "zombie", 1):  "zombie_loss.png",
        ("lose", "zombie", 2):  "zombie_loss_girl.png",
    }

    # fallback backgrounds if a specific one isn’t found
    FALLBACK = {
        "win":  "victory.png",
        "lose": "loss.png"
    }

    bg_name = BG_TABLE.get((result, map_key, player_id), FALLBACK[result])
    bg_path = os.path.join("Gui", "Utilities", bg_name)

    # If file missing, fallback again
    if not os.path.exists(bg_path):
        bg_path = os.path.join("Gui", "Utilities", FALLBACK[result])

    bg = pygame.image.load(bg_path).convert()
    bg = pygame.transform.scale(bg, (WIDTH, HEIGHT))

    # Fonts
    title_font = pygame.font.Font(FONT_PATH, 86)
    button_font = pygame.font.Font(FONT_PATH, 16)

    # Colors
    RED   = (255, 20, 20)
    GREEN = (40, 255, 40)
    TITLE_COLOR = GREEN if result == "win" else RED

    BTN_COLOR = (170, 0, 0)
    BTN_HOVER = (255, 40, 40)
    WHITE = (255, 255, 255)

    # Buttons
    BTN_W, BTN_H = 260, 48
    btn_y = HEIGHT - 85
    restart_btn = pygame.Rect(WIDTH // 2 - BTN_W - 20, btn_y, BTN_W, BTN_H)
    modes_btn   = pygame.Rect(WIDTH // 2 + 20, btn_y, BTN_W, BTN_H)

    text_str = "YOU WIN!" if result == "win" else "YOU LOSE!"
    t = 0

    while True:
        t += 1
        screen.blit(bg, (0, 0))

        float_y = HEIGHT // 2 + math.sin(t * 0.05) * 12
        text_surf = title_font.render(text_str, True, TITLE_COLOR)
        text_rect = text_surf.get_rect(center=(WIDTH // 2, float_y))
        screen.blit(text_surf, text_rect)

        mouse_pos = pygame.mouse.get_pos()

        def draw_button(rect, text):
            hover = rect.collidepoint(mouse_pos)
            color = BTN_HOVER if hover else BTN_COLOR
            pygame.draw.rect(screen, color, rect, border_radius=10)
            pygame.draw.rect(screen, WHITE, rect, 2, border_radius=10)
            txt = button_font.render(text, True, WHITE)
            screen.blit(txt, txt.get_rect(center=rect.center))

        draw_button(restart_btn, "RESTART GAME")
        draw_button(modes_btn, "RETURN TO MODES")

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "exit"
            if event.type == pygame.MOUSEBUTTONDOWN:
                if restart_btn.collidepoint(event.pos):
                    return "restart"
                if modes_btn.collidepoint(event.pos):
                    return "modes"

        pygame.display.flip()
        clock.tick(60)
