import pygame
import sys
import os

def modes_screen():
    pygame.init()

    screen = pygame.display.set_mode((1200, 650))
    pygame.display.set_caption("Choose Game Mode")
    clock = pygame.time.Clock()

    title_font = pygame.font.SysFont("Arial", 48, bold=True)
    btn_font = pygame.font.SysFont("Arial", 26, bold=True)

    # ---------- LOAD BACKGROUND IMAGE ----------
    try:
        bg_path = os.path.join("Gui","Utilities","Background.png")
        bg_image = pygame.image.load(bg_path)
        bg_image = pygame.transform.scale(bg_image, (1200, 650))
    except pygame.error as e:
        print("Error loading background image:", e)
        bg_image = None

    # ---------- BUTTON CONFIG ----------
    btn_size = 200
    spacing = 50
    center_y = 300
    total_width = btn_size * 3 + spacing * 2
    start_x = (1200 - total_width) // 2

    edu_btn = pygame.Rect(start_x, center_y, btn_size, btn_size)
    killer_btn = pygame.Rect(start_x + btn_size + spacing, center_y, btn_size, btn_size)
    race_btn = pygame.Rect(start_x + (btn_size + spacing) * 2, center_y, btn_size, btn_size)

    def draw_button(rect, text):
        mouse_pos = pygame.mouse.get_pos()
        color = (240, 110, 105) if rect.collidepoint(mouse_pos) else (226, 90, 86)
        pygame.draw.rect(screen, color, rect, border_radius=20)
        # text
        words = text.split(" ")
        lines, line = [], ""
        for word in words:
            test = line + word + " "
            if btn_font.size(test)[0] <= rect.width - 20:
                line = test
            else:
                lines.append(line)
                line = word + " "
        lines.append(line)
        for i, l in enumerate(lines):
            txt = btn_font.render(l, True, (255, 255, 255))
            screen.blit(txt, txt.get_rect(center=(rect.centerx, rect.centery - 10 + i * 28)))

    running = True
    while running:
        # background
        if bg_image:
            screen.blit(bg_image, (0, 0))
        else:
            screen.fill((23, 156, 255))

        # ---------- LOAD RETRO FONT FOR TITLE ----------
        font_path = os.path.join("Gui","Utilities", "pixel.ttf")  # path to your .ttf font
        try:
            title_font = pygame.font.Font(font_path, 64)  # 64 = font size
        except:
            print("Retro font not found! Using default font.")
            title_font = pygame.font.SysFont("Arial", 64, bold=True)

        # ---------- TITLE COLOR ----------
        TITLE_COLOR = (254, 225, 77)  # hex #fee14d

        # ---------- DRAW TITLE ----------
        title_surface = title_font.render("Choose Your Mode", True, TITLE_COLOR)
        screen.blit(title_surface, title_surface.get_rect(center=(600, 150)))

        # buttons
        draw_button(edu_btn, "Educational Mode")
        draw_button(killer_btn, "Killer Mode")
        draw_button(race_btn, "Race Mode")

        # events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                if edu_btn.collidepoint(event.pos):
                    return "educational"
                if killer_btn.collidepoint(event.pos):
                    return "killer"
                if race_btn.collidepoint(event.pos):
                    return "race"

        pygame.display.flip()
        clock.tick(60)

