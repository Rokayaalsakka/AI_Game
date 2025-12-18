import pygame
import sys
import time
import math

pygame.init()
WIDTH, HEIGHT = 1200, 650
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Som3a w elAsdeka2")
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)

try:
    bg_img = pygame.image.load('background.png').convert_alpha()
    bg_img = pygame.transform.scale(bg_img, (WIDTH, HEIGHT))
    original_text_img = pygame.image.load('Semsem w elAsdeka2 text.png').convert_alpha() 
    TEXT_SCALE_FACTOR = 0.85
    target_width = int(WIDTH * TEXT_SCALE_FACTOR)
    target_height = int(original_text_img.get_height() * (target_width / original_text_img.get_width()))
    text_img = pygame.transform.smoothscale(original_text_img, (target_width, target_height))

except Exception as e:
    print(f"Error: {e}")
    bg_img = pygame.Surface((WIDTH, HEIGHT))
    text_img = pygame.Surface((100, 50))

BREATH_SPEED = 4
BREATH_INTENSITY = 0.04 
FADE_SPEED = 5 
start_time = time.time()
alpha_text = 255
show_buttons = False
clock = pygame.time.Clock()

user_text = ""
pass_text = ""
active_field = "username" 
login_message = ""   

def draw_buttons():
    LIGHT_YELLOW = (255, 225, 77) 
    BLUE = (23, 156, 255)
    try:
        font = pygame.font.Font('PressStart2P-Regular.ttf', 25) 
    except:
        font = pygame.font.SysFont('Courier New', 24, bold=True)
    btn_w, btn_h = 300, 100
    center_x = (WIDTH // 2) - (btn_w // 2)

    login_rect = pygame.Rect(center_x, (HEIGHT // 2) - 100, btn_w, btn_h)
    pygame.draw.rect(screen, LIGHT_YELLOW, login_rect, border_radius=25)
    pygame.draw.rect(screen, BLUE, login_rect, 2, border_radius=25)
    login_text = font.render("Login", True, BLUE)
    screen.blit(login_text, (login_rect.centerx - login_text.get_width()//2, 
                             login_rect.centery - login_text.get_height()//2))

    signup_rect = pygame.Rect(center_x, login_rect.bottom + 25, btn_w, btn_h)
    pygame.draw.rect(screen, LIGHT_YELLOW, signup_rect, border_radius=25)
    pygame.draw.rect(screen, BLUE, signup_rect, 2, border_radius=25)
    signup_text = font.render("Sign Up", True, BLUE)
    screen.blit(signup_text, (signup_rect.centerx - signup_text.get_width()//2, 
                              signup_rect.centery - signup_text.get_height()//2))

while True:
    elapsed = time.time() - start_time
    screen.blit(bg_img, (0, 0)) 

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

    if elapsed < 2.0:
        breath_scale = 1 + BREATH_INTENSITY * math.sin(time.time() * BREATH_SPEED)
        t_w = int(text_img.get_width() * breath_scale)
        t_h = int(text_img.get_height() * breath_scale)
        scaled_text = pygame.transform.smoothscale(text_img, (t_w, t_h))
        screen.blit(scaled_text, (WIDTH//2 - t_w//2, HEIGHT//2 - t_h//2 - 30))

    elif 2.0 <= elapsed < 3.0:
        alpha_text = max(0, alpha_text - FADE_SPEED)
        text_img.set_alpha(alpha_text)
        screen.blit(text_img, (WIDTH//2 - text_img.get_width()//2, HEIGHT//2 - text_img.get_height()//2 - 30))

    else:
        show_buttons = True

    if show_buttons:
        draw_buttons()

    pygame.display.flip()
    clock.tick(60)