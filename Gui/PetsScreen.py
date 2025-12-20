import pygame
import os
from stats.stats_manager import StatsManager

# ---------------- PATHS ----------------
GUI_DIR = os.path.dirname(os.path.abspath(__file__))
UTILS_DIR = os.path.join(GUI_DIR, "Utilities")

# ---------------- PET DEFINITIONS ----------------
PETS = [
    {
        "name": "BFS Pet",
        "image": "BFS2.png",
        "description": "I explore level by level!"
    },
    {
        "name": "DFS Pet",
        "image": "DFS2.png",
        "description": "I go deep first, exploring thoroughly!"
    },
    {
        "name": "A* Pet",
        "image": "Astar2.png",
        "description": "I find the optimal path using heuristics."
    },
    {
        "name": "Greedy Pet",
        "image": "Greedy2.png",
        "description": "I use a greedy approach to find the best path."     
    },
    {
        "name": "IDA* Pet",
        "image": "IDA2.png",    
        "description": "I combine depth-first search with heuristics!"
    },
    {
        "name": "UCS Pet",
        "image": "UCS2.png",
        "description": "I find the least costly path!"
    }
]

# ---------------- WINDOW CONFIG ----------------
SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 720

BG_COLOR = (135, 180, 235)
TEXT_COLOR = (35, 35, 55)
HOVER_BORDER = (255, 200, 100)
NORMAL_BORDER = (80, 120, 180)


def pet_selection_window(username: str, mode: str):
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Select Your Pet")
    clock = pygame.time.Clock()

    # ---------------- STATS MANAGER ----------------
    stats_manager = StatsManager(username)

    # ---------------- FONTS (BIG) ----------------
    title_font = pygame.font.SysFont("Arial", 46, bold=True)
    desc_font = pygame.font.SysFont("Arial", 30)
    stat_font = pygame.font.SysFont("Arial", 26)
    arrow_font = pygame.font.SysFont("Arial", 90, bold=True)

    # ---------------- LOAD PET IMAGES ----------------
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

        # ---------------- PET NAME (TOP) ----------------
        name_text = title_font.render(pet["name"], True, TEXT_COLOR)
        screen.blit(
            name_text,
            name_text.get_rect(center=(SCREEN_WIDTH // 2, 70))
        )

        # ---------------- PET IMAGE ----------------
        pet_rect = pet_img.get_rect(center=(SCREEN_WIDTH // 2, 290))

        border_color = (
            HOVER_BORDER if pet_rect.collidepoint(mouse_pos)
            else NORMAL_BORDER
        )
        pygame.draw.rect(
            screen,
            border_color,
            pet_rect.inflate(16, 16),
            5
        )
        screen.blit(pet_img, pet_rect)

        # ---------------- DESCRIPTION ----------------
        desc_text = desc_font.render(pet["description"], True, TEXT_COLOR)
        screen.blit(
            desc_text,
            desc_text.get_rect(center=(SCREEN_WIDTH // 2, 520))
        )

        # ---------------- PET STATS (FROM JSON) ----------------
        pet_stats = stats_manager.get_pet_stats(pet["name"], mode)

        stats = [
            f"Games Used: {pet_stats['games_used']}",
            f"Games Won: {pet_stats['games_won']}",
            f"Games Lost: {pet_stats['games_lost']}",
            f"Best Time: {pet_stats['best_time'] or '-'}"
        ]

        start_x = SCREEN_WIDTH // 2 - 300
        start_y = 565

        for i, stat in enumerate(stats):
            text = stat_font.render(stat, True, TEXT_COLOR)
            x = start_x + (i % 2) * 380
            y = start_y + (i // 2) * 45
            screen.blit(text, (x, y))

        # ---------------- SLIDER ARROWS ----------------
        left_arrow = arrow_font.render("<", True, TEXT_COLOR)
        right_arrow = arrow_font.render(">", True, TEXT_COLOR)

        left_rect = left_arrow.get_rect(center=(90, SCREEN_HEIGHT // 2))
        right_rect = right_arrow.get_rect(center=(SCREEN_WIDTH - 90, SCREEN_HEIGHT // 2))

        screen.blit(left_arrow, left_rect)
        screen.blit(right_arrow, right_rect)

        # ---------------- EVENTS ----------------
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return None

            if event.type == pygame.MOUSEBUTTONDOWN:
                if pet_rect.collidepoint(event.pos):
                    pygame.quit()
                    return pet["name"]

                elif left_rect.collidepoint(event.pos):
                    current_index = (current_index - 1) % len(PETS)

                elif right_rect.collidepoint(event.pos):
                    current_index = (current_index + 1) % len(PETS)

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    return None


# ---------------- RUN STANDALONE (FOR TESTING) ----------------
if __name__ == "__main__":
    pet_selection_window("test_user", "race")
