import pygame
import sys
import time
import math
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from persistence.user_manager import signup_user, login_user

pygame.init()
pygame.mixer.init()

try:
    click_sound = pygame.mixer.Sound('Gui/Utilities/clicking sound.wav') 
    start_jingle = pygame.mixer.Sound('Gui/Utilities/openingsound.mp3')
    start_jingle.set_volume(0.5) 
except:
    click_sound = None
    start_jingle = None
    print("Sound file not found, skipping audio.")

WIDTH, HEIGHT = 1200, 650
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Som3a w elAsdeka2")
clock = pygame.time.Clock()

MY_YELLOW = (255, 225, 77)
LIGHT_BLUE = (23, 156, 255)
BLUE = (0, 0, 255)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)

try:
    bg_img = pygame.transform.scale(pygame.image.load('Gui/Utilities/background.png').convert_alpha(), (WIDTH, HEIGHT))
    original_text_img = pygame.image.load('Gui/Utilities/Semsem w elAsdeka2 text.png').convert_alpha()
    eye_open = pygame.transform.scale(pygame.image.load('Gui/Utilities/view.png').convert_alpha(), (30, 30))
    eye_closed = pygame.transform.scale(pygame.image.load('Gui/Utilities/hide.png').convert_alpha(), (30, 30))
    font = pygame.font.Font('Gui/Utilities/PressStart2P-Regular.ttf', 18)
    btn_font = pygame.font.Font('Gui/Utilities/PressStart2P-Regular.ttf', 22)
except:
    bg_img = pygame.Surface((WIDTH, HEIGHT)); bg_img.fill((0, 0, 0))
    eye_open = pygame.Surface((30, 30)); eye_open.fill((0, 255, 0))
    eye_closed = pygame.Surface((30, 30)); eye_closed.fill((255, 0, 0))
    font = pygame.font.SysFont('Arial', 20, bold=True)
    btn_font = pygame.font.SysFont('Arial', 24, bold=True)
    original_text_img = pygame.Surface((400, 100)); original_text_img.fill(MY_YELLOW)

BREATH_DURATION = 1.0
MOVE_DURATION = 1.5

START_W = int(WIDTH * 0.8)
END_W = int(WIDTH * 0.5)
START_Y = HEIGHT // 2
END_Y = 150

btn_w, btn_h = 320, 90
login_rect = pygame.Rect(WIDTH//2 - btn_w//2, HEIGHT//2 - 20, btn_w, btn_h)
signup_rect = pygame.Rect(WIDTH//2 - btn_w//2, login_rect.bottom + 20, btn_w, btn_h)
back_rect = pygame.Rect(20, 20, 140, 55)
submit_rect = pygame.Rect(WIDTH//2 - 150, HEIGHT//2 + 120, 300, 60)
eye_rect = pygame.Rect(0, 0, 30, 30)


def login_screen():
    UI_STATE = "START_ANIM"
    start_time = time.time()
    
    auth_mode = ""
    active_field = "username"
    user_text, pass_text = "", ""
    show_password = False
    login_msg = ""

    if start_jingle:
        start_jingle.play()

    while True:
        screen.blit(bg_img, (0, 0))
        current_time = time.time()
        elapsed = current_time - start_time

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return None

            # Menu buttons
            if UI_STATE == "MENU":
                if event.type == pygame.MOUSEBUTTONDOWN:
                    if login_rect.collidepoint(event.pos):
                        if click_sound: click_sound.play()
                        UI_STATE, auth_mode = "FORM", "LOGIN"
                    elif signup_rect.collidepoint(event.pos):
                        if click_sound: click_sound.play()
                        UI_STATE, auth_mode = "FORM", "SIGN UP"

            # Form buttons & input
            elif UI_STATE == "FORM":
                u_box = pygame.Rect(WIDTH//2 - 60, HEIGHT//2 - 20, 320, 50) 
                p_box = pygame.Rect(WIDTH//2 - 60, HEIGHT//2 + 40, 320, 50)
                submit_rect.y = HEIGHT//2 + 180
                eye_rect.topleft = (p_box.right - 45, p_box.y + 10)

                if event.type == pygame.MOUSEBUTTONDOWN:
                    if back_rect.collidepoint(event.pos):
                        if click_sound: click_sound.play()
                        UI_STATE = "MENU"
                        user_text, pass_text, login_msg = "", "", ""
                    elif eye_rect.collidepoint(event.pos):
                        show_password = not show_password 
                    elif u_box.collidepoint(event.pos):
                        active_field = "username"
                    elif p_box.collidepoint(event.pos):
                        active_field = "password"
                    elif submit_rect.collidepoint(event.pos):
                        if click_sound: click_sound.play()
                        if not user_text.strip() or not pass_text.strip():
                            login_msg = "FIELDS CANNOT BE EMPTY"
                        else:
                            if auth_mode == "LOGIN":
                                if login_user(user_text, pass_text): 
                                    if start_jingle: start_jingle.fadeout(1000)
                                    login_msg = "SUCCESS!"
                                    return user_text  # return the logged-in username
                                else: 
                                    login_msg = "WRONG DETAILS"
                            else:                    
                                if signup_user(user_text, pass_text): 
                                    if start_jingle: start_jingle.fadeout(1000)
                                    # Automatically log the user in after signup
                                    if login_user(user_text, pass_text):
                                        return user_text  # start the game immediately
                                    else:
                                        login_msg = "ERROR LOGGING IN"
                                else: 
                                    login_msg = "USER EXISTS"


                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_BACKSPACE:
                        if active_field == "username": user_text = user_text[:-1]
                        else: pass_text = pass_text[:-1]
                    elif event.key == pygame.K_TAB:
                        active_field = "password" if active_field == "username" else "username"
                    else:
                        if event.unicode.isprintable():
                            if active_field == "username" and len(user_text) < 15:
                                user_text += event.unicode
                            elif active_field == "password" and len(pass_text) < 15:
                                pass_text += event.unicode

        # Animation
        if UI_STATE == "START_ANIM":
            if elapsed < BREATH_DURATION:
                scale = 1 + 0.03 * math.sin(current_time * 4)
                curr_w = int(START_W * scale)
                curr_h = int(original_text_img.get_height() * (curr_w / original_text_img.get_width()))
                title_surf = pygame.transform.smoothscale(original_text_img, (curr_w, curr_h))
                screen.blit(title_surf, (WIDTH//2 - curr_w//2, START_Y - curr_h//2))
            elif elapsed < (BREATH_DURATION + MOVE_DURATION):
                progress = (elapsed - BREATH_DURATION) / MOVE_DURATION
                curr_w = int(START_W + (END_W - START_W) * progress)
                curr_y = int(START_Y + (END_Y - START_Y) * progress)
                curr_h = int(original_text_img.get_height() * (curr_w / original_text_img.get_width()))
                title_surf = pygame.transform.smoothscale(original_text_img, (curr_w, curr_h))
                screen.blit(title_surf, (WIDTH//2 - curr_w//2, curr_y - curr_h//2))
            else:
                UI_STATE = "MENU"

        # Draw title
        if UI_STATE in ["MENU", "FORM"]:
            curr_h = int(original_text_img.get_height() * (END_W / original_text_img.get_width()))
            title_surf = pygame.transform.smoothscale(original_text_img, (END_W, curr_h))
            screen.blit(title_surf, (WIDTH//2 - END_W//2, END_Y - curr_h//2))

        # Draw menu buttons
        if UI_STATE == "MENU":
            mouse_pos = pygame.mouse.get_pos()
            for rect, txt in [(login_rect, "LOGIN"), (signup_rect, "SIGN UP")]:
                is_hovered = rect.collidepoint(mouse_pos)
                current_btn_color = (255, 240, 150) if is_hovered else MY_YELLOW
                current_border_color = WHITE if is_hovered else LIGHT_BLUE
                if is_hovered:
                    pygame.draw.rect(screen, WHITE, rect.inflate(10, 10), border_radius=30, width=2)
                pygame.draw.rect(screen, current_btn_color, rect, border_radius=25)
                pygame.draw.rect(screen, current_border_color, rect, 4, border_radius=25)
                lbl = btn_font.render(txt, True, BLUE)
                screen.blit(lbl, (rect.centerx - lbl.get_width()//2, rect.centery - lbl.get_height()//2))

        # Draw form
        elif UI_STATE == "FORM":
            mouse_pos = pygame.mouse.get_pos()
            # Back button
            is_back_hovered = back_rect.collidepoint(mouse_pos)
            back_btn_color = (255, 240, 150) if is_back_hovered else MY_YELLOW
            pygame.draw.rect(screen, back_btn_color, back_rect, border_radius=12)
            if is_back_hovered:
                pygame.draw.rect(screen, WHITE, back_rect, 2, border_radius=12)
            back_surf = font.render("BACK", True, BLUE)
            screen.blit(back_surf, (back_rect.centerx - back_surf.get_width()//2, back_rect.centery - back_surf.get_height()//2))

            u_box = pygame.Rect(WIDTH//2 - 60, HEIGHT//2 - 20, 320, 50)
            p_box = pygame.Rect(WIDTH//2 - 60, HEIGHT//2 + 40, 320, 50)
            u_label = font.render("USERNAME:", True, MY_YELLOW if active_field == "username" else BLUE)
            p_label = font.render("PASSWORD:", True, MY_YELLOW if active_field == "password" else BLUE)
            screen.blit(u_label, (u_box.x - 240, u_box.y + 15))
            screen.blit(p_label, (p_box.x - 240, p_box.y + 15))

            for box, field in [(u_box, "username"), (p_box, "password")]:
                pygame.draw.rect(screen, WHITE, box, border_radius=15)
                color = MY_YELLOW if active_field == field else LIGHT_BLUE
                pygame.draw.rect(screen, color, box, 3, border_radius=15)

            display_p = pass_text if show_password else "*" * len(pass_text)
            screen.blit(font.render(user_text, True, BLACK), (u_box.x + 15, u_box.y + 15))
            screen.blit(font.render(display_p, True, BLACK), (p_box.x + 15, p_box.y + 15))
            eye_rect.topleft = (p_box.right - 45, p_box.y + 10)
            screen.blit(eye_closed if show_password else eye_open, (eye_rect.x, eye_rect.y))

            # Submit button
            submit_rect.y = HEIGHT//2 + 180
            is_submit_hovered = submit_rect.collidepoint(mouse_pos)
            submit_btn_color = (255, 240, 150) if is_submit_hovered else MY_YELLOW
            pygame.draw.rect(screen, submit_btn_color, submit_rect, border_radius=20)
            pygame.draw.rect(screen, WHITE if is_submit_hovered else LIGHT_BLUE, submit_rect, 3, border_radius=20)
            sub_lbl = btn_font.render(auth_mode, True, BLUE)
            screen.blit(sub_lbl, (submit_rect.centerx - sub_lbl.get_width()//2, submit_rect.centery - sub_lbl.get_height()//2))

            # Message
            msg_surf = font.render(login_msg, True, (255, 0, 0))
            screen.blit(msg_surf, (WIDTH//2 - msg_surf.get_width()//2, u_box.y - 60))

        pygame.display.flip()
        clock.tick(60)
