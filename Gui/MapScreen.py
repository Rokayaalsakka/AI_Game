import pygame
import sys
import os

def map_select_screen(mode="normal"):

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
    pygame.display.set_caption("Choose Map")
    clock = pygame.time.Clock()

    # ---------- THEME ----------
    if mode == "killer":
        BG_IMAGE = "KillerBackgroundMap.png"
        TITLE_COLOR = (200, 30, 30)
        BTN_COLOR = (150, 0, 0)
        BTN_HOVER = (200, 30, 30)
        BORDER_COLOR = (255, 80, 80)
        TEXT_COLOR = (255, 255, 255)
    else:
        BG_IMAGE = "MapBackground.png"
        TITLE_COLOR = (254, 225, 77)
        BTN_COLOR = (226, 90, 86)
        BTN_HOVER = (240, 110, 105)
        BORDER_COLOR = (255, 255, 255)
        TEXT_COLOR = (255, 255, 255)

    # ---------- VERTICAL POSITIONS ----------
    TOP_OFFSET = -30
    TITLE_Y = 90 + TOP_OFFSET
    MAP_Y = 320 + TOP_OFFSET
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

    # ---------- MAP DATA ----------
    # ---------- MAP DATA ----------
    if mode == "killer":
        maps = [
            {
                "name": "Haunted Map",
                "image": pygame.image.load(
                    os.path.join("Gui", "Utilities", "KillerMap1.png")
                ).convert_alpha(),
                "file": "maps/KillerMap1.json"
            },
            {
                "name": "Zombie Map",
                "image": pygame.image.load(
                    os.path.join("Gui", "Utilities", "KillerMap2.png")
                ).convert_alpha(),
                "file": "maps/KillerMap2.json"
            }
        ]
    else:
        maps = [
            {
                "name": "Classic Map",
                "image": pygame.image.load(
                    os.path.join("Gui", "Utilities", "map.png")
                ).convert_alpha(),
                "file": "maps/map.json"
            },
            {
                "name": "Wedding Map",
                "image": pygame.image.load(
                    os.path.join("Gui", "Utilities", "WeddingMap.png")
                ).convert_alpha(),
                "file": "maps/map1.json"
            }
        ]


    # ---------- MAP SIZES ----------
    MAIN_SIZE = (520, 360)
    SIDE_SIZE = (380, 260)

    for m in maps:
        m["main"] = pygame.transform.scale(m["image"], MAIN_SIZE)
        m["side"] = pygame.transform.scale(m["image"], SIDE_SIZE)

    current = 0

    # ---------- BUTTONS ----------
    left_btn = pygame.Rect(220, MAP_Y - 30, 60, 60)
    right_btn = pygame.Rect(920, MAP_Y - 30, 60, 60)
    choose_btn = pygame.Rect(WIDTH // 2 - 150, HEIGHT - 130, 300, 60)
    back_btn = pygame.Rect(20, HEIGHT - 70, 150, 50)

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
        title = title_font.render("Choose Your Map", True, TITLE_COLOR)
        screen.blit(title, title.get_rect(center=(WIDTH // 2, TITLE_Y)))

        # SLIDER
        center_x = WIDTH // 2
        spacing = 340

        prev_i = (current - 1) % len(maps)
        next_i = (current + 1) % len(maps)

        # LEFT MAP
        left_img = maps[prev_i]["side"]
        left_rect = left_img.get_rect(center=(center_x - spacing, MAP_Y))
        screen.blit(left_img, left_rect)

        # RIGHT MAP
        right_img = maps[next_i]["side"]
        right_rect = right_img.get_rect(center=(center_x + spacing, MAP_Y))
        screen.blit(right_img, right_rect)

        # DARKEN SIDES
        overlay = pygame.Surface(left_img.get_size(), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 120))
        screen.blit(overlay, left_rect)
        screen.blit(overlay, right_rect)

        # CENTER MAP
        center_img = maps[current]["main"]
        center_rect = center_img.get_rect(center=(center_x, MAP_Y))
        screen.blit(center_img, center_rect)
        pygame.draw.rect(screen, BORDER_COLOR, center_rect, 4)

        # MAP NAME
        name_text = small_font.render(maps[current]["name"], True, TEXT_COLOR)
        screen.blit(name_text, name_text.get_rect(center=(WIDTH // 2, NAME_Y)))

        # BUTTONS
        draw_button(left_btn, "<")
        draw_button(right_btn, ">")
        draw_button(choose_btn, "CHOOSE")
        draw_button(back_btn, "BACK")

        # EVENTS
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.MOUSEBUTTONDOWN:
                if left_btn.collidepoint(event.pos):
                    play_click()
                    current = (current - 1) % len(maps)

                if right_btn.collidepoint(event.pos):
                    play_click()
                    current = (current + 1) % len(maps)

                if choose_btn.collidepoint(event.pos):
                    play_click()
                    return maps[current]["file"]
                if back_btn.collidepoint(event.pos):  # BACK button clicked
                    play_click()
                    return None

        pygame.display.flip()
        clock.tick(60)
