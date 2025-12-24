import pygame
import sys
import os
from Gui.PlayerStatsScreen import player_stats_screen
def player_select_screen(username, map_file, mode="killer"):
    pygame.init()
    pygame.mixer.init()

    # ---------- CLICK SOUND ----------
    click_sound = None
    try:
        click_sound = pygame.mixer.Sound(
            os.path.join("Gui", "Utilities", "clicking sound.wav")
        )
    except:
        print("Click sound not found")

    def play_click():
        if click_sound:
            click_sound.play()

    WIDTH, HEIGHT = 1200, 650
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Choose Player")
    clock = pygame.time.Clock()

    # ---------- THEME (same as killer map screen) ----------
    BG_IMAGE = "KillerBackgroundMap.png"
    TITLE_COLOR = (200, 30, 30)
    BTN_COLOR = (150, 0, 0)
    BTN_HOVER = (200, 30, 30)
    BORDER_COLOR = (255, 80, 80)
    TEXT_COLOR = (255, 255, 255)

    # ---------- POSITIONS ----------
    TOP_OFFSET = -30
    TITLE_Y = 90 + TOP_OFFSET
    PLAYER_Y = 320 + TOP_OFFSET
    NAME_Y = 520 + TOP_OFFSET

    # ---------- BACKGROUND ----------
    bg = pygame.image.load(
        os.path.join("Gui", "Utilities", BG_IMAGE)
    ).convert_alpha()
    bg = pygame.transform.scale(bg, (WIDTH, HEIGHT))

    # ---------- FONT ----------
    font_path = os.path.join("Gui", "Utilities", "PressStart2P-Regular.ttf")
    title_font = pygame.font.Font(font_path, 48)
    small_font = pygame.font.Font(font_path, 22)

    # ---------- PLAYER DATA ----------
    players = [
        {
            "name": "Player 1",
            "image": pygame.image.load(
                os.path.join("Gui", "Utilities", "player_standing.png")
            ).convert_alpha(),
            "id": 1
        },
        {
            "name": "Player 2",
            "image": pygame.image.load(
                os.path.join("Gui", "Utilities", "player2_standing.png")
            ).convert_alpha(),
            "id": 2
        }
    ]

    # ---------- SIZES ----------
    def scale_by_height(img, target_h):
        w, h = img.get_size()
        scale = target_h / h
        return pygame.transform.scale(img, (int(w * scale), int(h * scale)))

    MAIN_H = 360   # fills center nicely
    SIDE_H = 260   # side preview size

    for p in players:
        p["main"] = scale_by_height(p["image"], MAIN_H)
        p["side"] = scale_by_height(p["image"], SIDE_H)

    current = 0

    # ---------- BUTTONS ----------
    left_btn = pygame.Rect(220, PLAYER_Y - 30, 60, 60)
    right_btn = pygame.Rect(920, PLAYER_Y - 30, 60, 60)
    choose_btn = pygame.Rect(WIDTH // 2 - 150, HEIGHT - 130, 300, 60)
    stats_btn = pygame.Rect(40, HEIGHT - 90, 280, 60)  # adjust position/size
    def draw_button(rect, text):
        hovered = rect.collidepoint(pygame.mouse.get_pos())
        color = BTN_HOVER if hovered else BTN_COLOR

        pygame.draw.rect(screen, color, rect, border_radius=12)
        pygame.draw.rect(screen, BORDER_COLOR, rect, 3, border_radius=12)

        label = small_font.render(text, True, TEXT_COLOR)
        screen.blit(label, label.get_rect(center=rect.center))

    # ---------- MAIN LOOP ----------
    running = True
    while running:
        screen.blit(bg, (0, 0))

        # TITLE
        title = title_font.render("Choose Your Player", True, TITLE_COLOR)
        screen.blit(title, title.get_rect(center=(WIDTH // 2, TITLE_Y)))

        # SLIDER LOGIC
        center_x = WIDTH // 2
        spacing = 340

        prev_i = (current - 1) % len(players)
        next_i = (current + 1) % len(players)

        # LEFT PLAYER
        left_img = players[prev_i]["side"]
        left_rect = left_img.get_rect(center=(center_x - spacing, PLAYER_Y))
        screen.blit(left_img, left_rect)

        # RIGHT PLAYER
        right_img = players[next_i]["side"]
        right_rect = right_img.get_rect(center=(center_x + spacing, PLAYER_Y))
        screen.blit(right_img, right_rect)

        # DARKEN SIDES
        #overlay = pygame.Surface(left_img.get_size(), pygame.SRCALPHA)
        #overlay.fill((0, 0, 0, 120))
        #screen.blit(overlay, left_rect)
        #screen.blit(overlay, right_rect)

        # CENTER PLAYER
        center_img = players[current]["main"]
        center_rect = center_img.get_rect(center=(center_x, PLAYER_Y))
        screen.blit(center_img, center_rect)
       # pygame.draw.rect(screen, BORDER_COLOR, center_rect, 4)

        # PLAYER NAME
        name_text = small_font.render(players[current]["name"], True, TEXT_COLOR)
        screen.blit(name_text, name_text.get_rect(center=(WIDTH // 2, NAME_Y)))

        # BUTTONS
        draw_button(left_btn, "<")
        draw_button(right_btn, ">")
        draw_button(choose_btn, "CHOOSE")
        draw_button(stats_btn, "PLAYER STATS") 


        # EVENTS
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return None


            if event.type == pygame.MOUSEBUTTONDOWN:
                if left_btn.collidepoint(event.pos):
                    play_click()
                    current = (current - 1) % len(players)

                if right_btn.collidepoint(event.pos):
                    play_click()
                    current = (current + 1) % len(players)

                if choose_btn.collidepoint(event.pos):
                    play_click()
                    return players[current]["id"]
                if stats_btn.collidepoint(event.pos):
                    play_click()
                    if mode == "killer":
                        map_file_for_stats = "maps/killermap1.png"
                    else:
                        map_file_for_stats = "maps/map1.json"  # adjust if you know the map
                    # show stats for selected player
                    player_stats_screen(
                        username=username, 
                        map_file=map_file_for_stats, 
                        mode=mode
                    )
        pygame.display.flip()
        clock.tick(60)
