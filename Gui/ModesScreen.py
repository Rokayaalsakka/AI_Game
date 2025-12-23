import pygame
import sys
import os

def modes_screen():
    pygame.init()
    pygame.mixer.init()

    # ---------- SOUND ----------
    click_sound_path = os.path.join("Gui", "Utilities", "clicking sound.wav")
    try:
        click_sound = pygame.mixer.Sound(click_sound_path)
    except:
        click_sound = None

    WIDTH, HEIGHT = 1200, 650
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Choose Game Mode")
    clock = pygame.time.Clock()

    # ---------- COLORS ----------
    MY_YELLOW = (254, 225, 77)
    WHITE = (255, 255, 255)
    BG_COLOR = (23, 156, 255)

    # ---------- FONT ----------
    font_path = os.path.join("Gui", "Utilities", "PressStart2P-Regular.ttf")
    try:
        title_font = pygame.font.Font(font_path, 64)
        btn_font = pygame.font.Font(font_path, 28)
    except:
        title_font = pygame.font.SysFont("Arial", 64, bold=True)
        btn_font = pygame.font.SysFont("Arial", 28, bold=True)

    # ---------- MODES ----------
    modes = ["educational", "killer", "race"]
    current_index = 0
    target_index = 0

    # ---------- LOAD BACKGROUNDS ----------
    mode_backgrounds = {}
    for mode in modes:
        img = pygame.image.load(
            os.path.join("Gui", "Utilities", f"{mode.capitalize()}Background.png")
        ).convert_alpha()
        mode_backgrounds[mode] = pygame.transform.scale(img, (WIDTH, HEIGHT))

    # ---------- LOAD BUTTON IMAGES ----------
    btn_size = 400
    mode_buttons = {}
    for mode in modes:
        img = pygame.image.load(
            os.path.join("Gui", "Utilities", f"{mode.capitalize()}Mode.png")
        ).convert_alpha()
        mode_buttons[mode] = pygame.transform.scale(img, (btn_size, btn_size))

    # ---------- SLIDER ANIMATION ----------
    slide_offset = 0
    SLIDE_SPEED = 25
    spacing = 400

    def draw_slider(offset):
        center_x = WIDTH // 2
        center_y = HEIGHT // 2 - 50

        for i, mode in enumerate(modes):
            pos = i - current_index + offset
            x = center_x + pos * spacing
            y = center_y

            scale = 1.0 if i == current_index else 0.7
            img = pygame.transform.scale(
                mode_buttons[mode],
                (int(btn_size * scale), int(btn_size * scale))
            )

            rect = img.get_rect(center=(x, y))
            screen.blit(img, rect)

            pygame.draw.rect(
                screen,
                MY_YELLOW if i == current_index else WHITE,
                rect,
                4
            )

            label = btn_font.render(mode.upper(), True, WHITE)
            label_rect = label.get_rect(center=(x, rect.bottom + 30))
            screen.blit(label, label_rect)

    # ---------- MAIN LOOP ----------
    running = True
    while running:
        screen.blit(mode_backgrounds[modes[current_index]], (0, 0))

        # overlay
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 80))
        screen.blit(overlay, (0, 0))


        # ----- SLIDE ANIMATION -----
        if current_index != target_index:
            direction = 1 if target_index > current_index else -1
            slide_offset -= direction * SLIDE_SPEED / spacing

            if abs(slide_offset) >= 1:
                current_index = target_index
                slide_offset = 0
        else:
            slide_offset = 0

        draw_slider(slide_offset)

        # ----- EVENTS -----
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RIGHT and target_index < len(modes) - 1:
                    target_index += 1
                    if click_sound: click_sound.play()

                if event.key == pygame.K_LEFT and target_index > 0:
                    target_index -= 1
                    if click_sound: click_sound.play()

                if event.key == pygame.K_RETURN:
                    if click_sound: click_sound.play()
                    return modes[current_index]

            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.pos[0] > WIDTH // 2 and target_index < len(modes) - 1:
                    target_index += 1
                elif event.pos[0] < WIDTH // 2 and target_index > 0:
                    target_index -= 1
                if click_sound: click_sound.play()

        pygame.display.flip()
        clock.tick(60)

# ---------- TEST ----------
if __name__ == "__main__":
    print("Selected:", modes_screen())
