import pygame
import sys
import os
import math

def win_loss_screen(result):   # result: "win" or "lose"
    pygame.init()

    WIDTH, HEIGHT = 1200, 650
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Game Result")
    clock = pygame.time.Clock()

    # ---------- ASSETS ----------
    BG_PATH = os.path.join("Gui", "Utilities", "youlosebg.png")
    FONT_PATH = os.path.join("Gui", "Utilities", "PressStart2P-Regular.ttf")

    bg = pygame.image.load(BG_PATH).convert()
    bg = pygame.transform.scale(bg, (WIDTH, HEIGHT))

    # Fonts
    title_font = pygame.font.Font(FONT_PATH, 86)   # BIG win/lose text
    button_font = pygame.font.Font(FONT_PATH, 16)  # SMALLER button text

    # Colors (strong red)
    RED = (255, 20, 20)
    BTN_COLOR = (170, 0, 0)
    BTN_HOVER = (255, 40, 40)
    WHITE = (255, 255, 255)

    # ---------- BUTTONS (EQUAL SIZE) ----------
    BTN_W, BTN_H = 260, 48
    btn_y = HEIGHT - 85

    restart_btn = pygame.Rect(WIDTH // 2 - BTN_W - 20, btn_y, BTN_W, BTN_H)
    modes_btn   = pygame.Rect(WIDTH // 2 + 20, btn_y, BTN_W, BTN_H)

    # ---------- TEXT ----------
    text_str = "YOU WIN!" if result == "win" else "YOU LOSE!"
    t = 0  # animation timer

    while True:
        t += 1
        screen.blit(bg, (0, 0))

        # -------- CENTER FLOATING TEXT --------
        float_y = HEIGHT // 2 + math.sin(t * 0.05) * 12
        text_surf = title_font.render(text_str, True, RED)
        text_rect = text_surf.get_rect(center=(WIDTH // 2, float_y))
        screen.blit(text_surf, text_rect)

        mouse_pos = pygame.mouse.get_pos()

        # -------- DRAW BUTTON FUNCTION --------
        def draw_button(rect, text):
            hover = rect.collidepoint(mouse_pos)
            color = BTN_HOVER if hover else BTN_COLOR
            pygame.draw.rect(screen, color, rect, border_radius=10)
            pygame.draw.rect(screen, WHITE, rect, 2, border_radius=10)

            txt = button_font.render(text, True, WHITE)
            screen.blit(txt, txt.get_rect(center=rect.center))

        draw_button(restart_btn, "RESTART GAME")
        draw_button(modes_btn, "RETURN TO MODES")

        # -------- EVENTS --------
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

# ---------- TEST ONLY ----------
if __name__ == "__main__":
    result = win_loss_screen("lose")
    print("Returned:", result)
