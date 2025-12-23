import pygame
import os
from stats.stats_manager import StatsManager

# ---------------- PATHS ----------------
GUI_DIR = os.path.dirname(os.path.abspath(__file__))
UTILS_DIR = os.path.join(GUI_DIR, "Utilities")

# ---------------- PET DEFINITIONS ----------------
PETS = [
    {"name": "BFS Pet", "image": "1.png", "description": "I explore level by level!"},
    {"name": "DFS Pet", "image": "2.png", "description": "I go deep first, exploring thoroughly!"},
    {"name": "A* Pet", "image": "3.png", "description": "I find the optimal path using heuristics."},
    {"name": "Greedy Pet", "image": "4.png", "description": "I use a greedy approach to find the best path."},
    {"name": "IDA* Pet", "image": "5.png", "description": "I combine depth-first search with heuristics!"},
    {"name": "UCS Pet", "image": "6.png", "description": "I find the least costly path!"}
]

# ---------------- WINDOW CONFIG ----------------
SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 650

PET_SCREEN_CONFIG = {
    "maps/map.json": {
        "bg_color": (23, 156, 255)   # blue
    },
    "maps/map1.json": {
        "bg_color": (255, 180, 200)  # wedding / pink
    }
}

HOVER_BORDER = (255, 200, 100)
NORMAL_BORDER = (80, 120, 180)
BOX_COLOR = (0, 0, 0, 180)  # semi-transparent black for stat boxes
TEXT_COLOR = (255, 255, 255)

def pet_selection_window(username: str, mode: str, map_file: str):

    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Select Your Pet")
    clock = pygame.time.Clock()

    stats_manager = StatsManager(username)
    cfg = PET_SCREEN_CONFIG.get(
    map_file,
        PET_SCREEN_CONFIG["maps/map.json"]
    )

    BG_COLOR = cfg["bg_color"]

    # ---------- LOAD FONTS ----------
    font_path = os.path.join(UTILS_DIR, "PressStart2P-Regular.ttf")
    title_font = pygame.font.Font(font_path, 46)
    desc_font = pygame.font.Font(font_path, 24)
    stat_font = pygame.font.Font(font_path, 20)
    arrow_font = pygame.font.Font(font_path, 90)

    # ---------- LOAD PET IMAGES ----------
    pet_images = {}
    for pet in PETS:
        path = os.path.join(UTILS_DIR, pet["image"])
        img = pygame.image.load(path).convert_alpha()
        pet_images[pet["name"]] = pygame.transform.scale(img, (380, 380))

    current_index = 0
    running = True

    while running:
        screen.fill(BG_COLOR)
        mouse_pos = pygame.mouse.get_pos()
        pet = PETS[current_index]
        pet_img = pet_images[pet["name"]]

        # ---------- PET NAME ----------
        name_text = title_font.render(pet["name"], True, TEXT_COLOR)
        screen.blit(name_text, name_text.get_rect(center=(SCREEN_WIDTH // 2, 70)))

        # ---------- PET IMAGE ----------
        pet_rect = pet_img.get_rect(center=(SCREEN_WIDTH // 2, 290))
        border_color = HOVER_BORDER if pet_rect.collidepoint(mouse_pos) else NORMAL_BORDER
        pygame.draw.rect(screen, border_color, pet_rect.inflate(16, 16), 5)
        screen.blit(pet_img, pet_rect)

        # ---------- DESCRIPTION ----------
        desc_text = desc_font.render(pet["description"], True, TEXT_COLOR)
        screen.blit(desc_text, desc_text.get_rect(center=(SCREEN_WIDTH // 2, 520)))

        # ---------- PET STATS IN BOXES ----------
        pet_stats = stats_manager.get_pet_stats(pet["name"], mode)
        stats = [
            f"Games Used: {pet_stats['games_used']}",
            f"Games Won: {pet_stats['games_won']}",
            f"Games Lost: {pet_stats['games_lost']}",
            f"Best Time: {pet_stats['best_time'] or '-'}"
        ]

        box_width = 280
        box_height = 60
        gap = 20
        total_width = 4 * box_width + 3 * gap
        start_x = (SCREEN_WIDTH - total_width) // 2
        y = SCREEN_HEIGHT - box_height - 30

        for i, stat in enumerate(stats):
            box_rect = pygame.Rect(start_x + i * (box_width + gap), y, box_width, box_height)
            pygame.draw.rect(screen,(254, 225, 77), box_rect, border_radius=8)
            pygame.draw.rect(screen, (255, 255, 255), box_rect, 3, border_radius=8)
            text_surface = stat_font.render(stat, True, TEXT_COLOR)
            screen.blit(text_surface, text_surface.get_rect(center=box_rect.center))

        # ---------- SLIDER ARROWS ----------
        left_arrow = arrow_font.render("<", True, TEXT_COLOR)
        right_arrow = arrow_font.render(">", True, TEXT_COLOR)
        left_rect = left_arrow.get_rect(center=(90, SCREEN_HEIGHT // 2))
        right_rect = right_arrow.get_rect(center=(SCREEN_WIDTH - 90, SCREEN_HEIGHT // 2))
        screen.blit(left_arrow, left_rect)
        screen.blit(right_arrow, right_rect)

        # ---------- EVENTS ----------
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return None
            if event.type == pygame.MOUSEBUTTONDOWN:
                if pet_rect.collidepoint(event.pos):
                    return pet["name"]
                elif left_rect.collidepoint(event.pos):
                    current_index = (current_index - 1) % len(PETS)
                elif right_rect.collidepoint(event.pos):
                    current_index = (current_index + 1) % len(PETS)

        pygame.display.flip()
        clock.tick(60)

    return None

# ---------------- RUN STANDALONE (FOR TESTING) ----------------
if __name__ == "__main__":
    pet_selection_window("test_user", "race")
