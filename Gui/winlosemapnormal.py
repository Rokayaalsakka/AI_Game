def win_lose_map_screen(mode, map_file, map_cfg, player_won, pet_name, username):
    import pygame
    import os

    pygame.init()
    pygame.mixer.init()
    screen_width, screen_height = 1200, 650
    screen = pygame.display.set_mode((screen_width, screen_height))
    pygame.display.set_caption("Som3a Wal Asdeka2 - Result")

    clock = pygame.time.Clock()

    # ---------- FONT ----------
    font_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Utilities", "PressStart2P-Regular.ttf")
    font = pygame.font.Font(font_path, 36)  # message font
    font_small = pygame.font.Font(font_path, 16) # button font

    GUI_DIR = os.path.dirname(os.path.abspath(__file__))

    # ---------- BACKGROUND ----------
    bg_image_file = map_cfg["win_bg"] if player_won else map_cfg["lose_bg"]
    bg_path = os.path.join(GUI_DIR, "Utilities", bg_image_file)
    bg_img = pygame.image.load(bg_path).convert()
    bg_img = pygame.transform.scale(bg_img, (screen_width, screen_height))

    # ---------- BUTTONS ----------
    button_w, button_h = 200, 60
    center_x = screen_width - button_w - 50
    start_y = screen_height // 2 - button_h
    gap = 20

    back_btn_rect = pygame.Rect(center_x, start_y, button_w, button_h)
    exit_btn_rect = pygame.Rect(center_x, start_y + button_h + gap, button_w, button_h)

# ---------- BUTTON COLORS ----------
    if map_file == "maps/map1.json":  # Wedding map
        COLOR_BTN = (254, 225, 77)       # yellow
        COLOR_BTN_HOVER = (255, 255, 150)  # lighter yellow on hover
    else:
        COLOR_BTN = (226, 90, 86)
        COLOR_BTN_HOVER = (240, 110, 105)

    COLOR_TEXT = (255, 255, 255) 
    MESSAGE_COLOR = (254, 225, 77) # yellow

    # ---------- MESSAGE ----------
    message = "Congratulations! You Won!" if player_won else "Game Over! You Lost!"
    # ---------- WIN SOUND (Wedding map only) ----------
    if map_file == "maps/map1.json" and player_won:
        try:
            zaghrota_path = os.path.join(GUI_DIR, "Utilities", "zaghrota.mp3")
            zaghrota_sound = pygame.mixer.Sound(zaghrota_path)
            zaghrota_sound.play()
        except:
            print("Zaghrota sound not found")
    if map_file == "maps/map1.json" and not player_won:
        try:
            breakup_path = os.path.join(GUI_DIR, "Utilities", "LoseSoundWedding.mp3")
            breakup_sound = pygame.mixer.Sound(breakup_path)
            breakup_sound.play()
        except:
            print("breakup sound not found")
    running = True
    while running:
        mouse_pos = pygame.mouse.get_pos()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return "EXIT"
            if event.type == pygame.MOUSEBUTTONDOWN:
                if back_btn_rect.collidepoint(event.pos):
                    return "MAIN_MENU"
                if exit_btn_rect.collidepoint(event.pos):
                    pygame.quit()
                    return "EXIT"

        # ---------- DRAW BACKGROUND ----------
        screen.blit(bg_img, (0, 0))

        # Draw top message
        text_surface = font.render(message, True, MESSAGE_COLOR)
        screen.blit(text_surface, (screen_width // 2 - text_surface.get_width() // 2, 50))

        # Draw buttons
        def draw_button(rect, text):
            color = COLOR_BTN_HOVER if rect.collidepoint(mouse_pos) else COLOR_BTN
            pygame.draw.rect(screen, color, rect, border_radius=12)
            txt = font_small.render(text, True, COLOR_TEXT)
            screen.blit(txt, txt.get_rect(center=rect.center))

        draw_button(back_btn_rect, "MAIN MENU")
        draw_button(exit_btn_rect, "QUIT")
        pygame.mixer.music.stop()
        pygame.display.flip()
        clock.tick(60)