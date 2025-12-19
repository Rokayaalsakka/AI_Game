import pygame
import sys
import os

def modes_screen():
    pygame.init()
    pygame.mixer.init()
    click_sound_path = os.path.join("Gui", "Utilities", "clicking sound.wav")
    try:
        click_sound = pygame.mixer.Sound(click_sound_path)
    except:
        click_sound = None
        print("Click sound not found!")
    screen = pygame.display.set_mode((1200, 650))
    pygame.display.set_caption("Choose Game Mode")
    clock = pygame.time.Clock()

    WIDTH, HEIGHT = 1200, 650

    # ---------- COLORS ----------
    MY_YELLOW = (254, 225, 77)
    BTN_COLOR = (226, 90, 86)
    BTN_HOVER = (240, 110, 105)
    BLUE = (0, 0, 255)
    WHITE = (255, 255, 255)
    BG_COLOR = (23, 156, 255)

    # ---------- LOAD BACKGROUND ----------
    try:
        bg_path = os.path.join("Gui", "Utilities", "ModesBackground.png")
        bg_image = pygame.transform.scale(pygame.image.load(bg_path).convert_alpha(), (WIDTH, HEIGHT))
    except:
        print("Background not found, using plain color")
        bg_image = None

    # ---------- LOAD FONT ----------
    font_path = os.path.join("Gui","Utilities", "PressStart2P-Regular.ttf")
    try:
        title_font = pygame.font.Font(font_path, 64)
        btn_font = pygame.font.Font(font_path, 28)
    except:
        title_font = pygame.font.SysFont("Arial", 64, bold=True)
        btn_font = pygame.font.SysFont("Arial", 28, bold=True)

    TITLE_COLOR = MY_YELLOW
    
    # ---------- BUTTON CONFIG ----------
    btn_size = 220
    spacing = 50
    center_y = 270
    total_width = btn_size * 3 + spacing * 2
    start_x = (WIDTH - total_width) // 2+50

    edu_btn = pygame.Rect(start_x, center_y, btn_size, btn_size)
    killer_btn = pygame.Rect(start_x + btn_size + spacing, center_y, btn_size, btn_size)
    race_btn = pygame.Rect(start_x + (btn_size + spacing) * 2, center_y, btn_size, btn_size)
    # ---------- LOAD MODE PREVIEW IMAGES ----------
    try:
        edu_img = pygame.image.load(os.path.join("Gui", "Utilities", "EducationalMode.png")).convert_alpha()
        killer_img = pygame.image.load(os.path.join("Gui", "Utilities", "KillerMode.png")).convert_alpha()
        race_img = pygame.image.load(os.path.join("Gui", "Utilities", "RaceMode.png")).convert_alpha()
    except:
        print("Mode images not found")
        pygame.quit()
        sys.exit()

    # scale images to button size
    edu_img = pygame.transform.scale(edu_img, (btn_size, btn_size))
    killer_img = pygame.transform.scale(killer_img, (btn_size, btn_size))
    race_img = pygame.transform.scale(race_img, (btn_size, btn_size))
    


    def draw_image_button(rect, image, label):
        mouse_pos = pygame.mouse.get_pos()
        hovered = rect.collidepoint(mouse_pos)

        # draw image
        screen.blit(image, rect)

        # hover overlay
        if hovered:
            overlay = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 80))  # darken on hover
            screen.blit(overlay, rect)

        # border
        pygame.draw.rect(
            screen,
            MY_YELLOW if hovered else WHITE,
            rect,
            4
        )

        # label text (bottom of image)
        text = btn_font.render(label, True, WHITE)
        text_rect = text.get_rect(center=(rect.centerx, rect.bottom + 22))
        screen.blit(text, text_rect)

    running = True
    while running:
        # draw background
        if bg_image:
            screen.blit(bg_image, (0, 0))
        else:
            screen.fill(BG_COLOR)

        # draw title
        title_surface = title_font.render("Choose Your Mode", True, TITLE_COLOR)
        screen.blit(title_surface, title_surface.get_rect(center=(WIDTH//2, 150)))

        # draw buttons
        draw_image_button(edu_btn, edu_img, "EDUCATIONAL")
        draw_image_button(killer_btn, killer_img, "KILLER")
        draw_image_button(race_btn, race_img, "RACE")

        # events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                if edu_btn.collidepoint(event.pos):
                    if click_sound: click_sound.play()
                    return "educational"
                if killer_btn.collidepoint(event.pos):
                    if click_sound: click_sound.play()
                    return "killer"
                if race_btn.collidepoint(event.pos):
                    if click_sound: click_sound.play()
                    return "race"

        pygame.display.flip()
        clock.tick(60)
