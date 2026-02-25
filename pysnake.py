import pygame
import sys
import random
import webbrowser
from collections import deque

# --- CONFIGURATION ---
CELL_SIZE = 20
GRID_WIDTH = 30
GRID_HEIGHT = 15
WIDTH = GRID_WIDTH * CELL_SIZE
HEIGHT = GRID_HEIGHT * CELL_SIZE

# Colors (Light Theme)
WHITE = (255, 255, 255)
LIGHT_GRAY = (240, 240, 240)
DARK_GRAY = (60, 60, 60)
GREEN = (46, 204, 113)
HEAD_GREEN = (39, 174, 96)
RED = (231, 76, 60)
GITHUB_BLACK = (0, 0, 0)

# Directions
UP = (-1, 0)
DOWN = (1, 0)
LEFT = (0, -1)
RIGHT = (0, 1)


class Button:
    def __init__(self, text, x, y, w, h, font):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = text
        self.font = font

    def draw(self, screen):
        mouse_pos = pygame.mouse.get_pos()
        color = LIGHT_GRAY if self.rect.collidepoint(mouse_pos) else WHITE
        pygame.draw.rect(screen, color, self.rect, border_radius=6)
        pygame.draw.rect(screen, DARK_GRAY, self.rect, 2, border_radius=6)

        text_surf = self.font.render(self.text, True, DARK_GRAY)
        text_rect = text_surf.get_rect(center=self.rect.center)
        screen.blit(text_surf, text_rect)

    def is_clicked(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            return self.rect.collidepoint(event.pos)
        return False


def draw_github_icon(screen, x, y, size=12):
    # Draw simple white GitHub icon (cat head style)
    radius = size // 2
    center = (x + radius, y + radius)
    pygame.draw.circle(screen, WHITE, center, radius)
    # Small ears
    pygame.draw.polygon(screen, WHITE, [(center[0]-radius+2, center[1]-2), (center[0]-2, center[1]-radius-1), (center[0]+1, center[1]-2)])
    pygame.draw.polygon(screen, WHITE, [(center[0]+radius-2, center[1]-2), (center[0]+2, center[1]-radius-1), (center[0]-1, center[1]-2)])


class PygameSnake:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("PySnake")
        self.clock = pygame.time.Clock()

        self.font = pygame.font.SysFont("Segoe UI", 20)
        self.small_font = pygame.font.SysFont("Segoe UI", 16)  # Smaller for GitHub link
        self.big_font = pygame.font.SysFont("Segoe UI", 34, bold=True)

        self.state = "menu"

        # Buttons
        self.new_game_btn = Button(
            "New Game",
            WIDTH // 2 - 80,
            HEIGHT // 2 - 20,
            160,
            40,
            self.font,
        )
        self.exit_btn = Button(
            "Exit",
            WIDTH // 2 - 80,
            HEIGHT // 2 + 35,
            160,
            40,
            self.font,
        )

        self.reset_game()

    def reset_game(self):
        self.snake = deque([(GRID_HEIGHT // 2, GRID_WIDTH // 4)])
        self.direction = RIGHT
        self.score = 0
        self.game_over = False
        self.food = None
        self.spawn_food()

    def spawn_food(self):
        while True:
            r = random.randint(0, GRID_HEIGHT - 1)
            c = random.randint(0, GRID_WIDTH - 1)
            if (r, c) not in self.snake:
                self.food = (r, c)
                break

    def update(self):
        if self.game_over:
            return

        head_row, head_col = self.snake[0]
        new_row = head_row + self.direction[0]
        new_col = head_col + self.direction[1]
        new_head = (new_row, new_col)

        if (
            new_row < 0
            or new_row >= GRID_HEIGHT
            or new_col < 0
            or new_col >= GRID_WIDTH
            or new_head in self.snake
        ):
            self.game_over = True
            self.state = "gameover"
            return

        self.snake.appendleft(new_head)

        if new_head == self.food:
            self.score += 10
            self.spawn_food()
        else:
            self.snake.pop()

    def draw_game(self):
        self.screen.fill(WHITE)
        pygame.draw.rect(self.screen, LIGHT_GRAY, (0, 0, WIDTH, HEIGHT))

        # Draw food
        food_rect = pygame.Rect(
            self.food[1] * CELL_SIZE,
            self.food[0] * CELL_SIZE,
            CELL_SIZE,
            CELL_SIZE,
        )
        pygame.draw.ellipse(self.screen, RED, food_rect)

        # Draw snake
        for i, (r, c) in enumerate(self.snake):
            rect = pygame.Rect(c * CELL_SIZE, r * CELL_SIZE, CELL_SIZE - 2, CELL_SIZE - 2)
            color = HEAD_GREEN if i == 0 else GREEN
            pygame.draw.rect(self.screen, color, rect, border_radius=4)

        # Score
        score_text = self.font.render(f"Score: {self.score}", True, DARK_GRAY)
        self.screen.blit(score_text, (WIDTH - 120, 10))

        if self.state == "gameover":
            overlay = self.big_font.render("Game Over", True, RED)
            overlay_rect = overlay.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 30))
            self.screen.blit(overlay, overlay_rect)

            restart_text = self.font.render("Press R to return to Menu", True, DARK_GRAY)
            restart_rect = restart_text.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 10))
            self.screen.blit(restart_text, restart_rect)

    def draw_menu(self):
        self.screen.fill(WHITE)
        title = self.big_font.render("PySnake", True, DARK_GRAY)
        title_rect = title.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 100))
        self.screen.blit(title, title_rect)

        self.new_game_btn.draw(self.screen)
        self.exit_btn.draw(self.screen)

        # Draw GitHub link at bottom center
        github_text = "https://github.com/ImmaGundam"
        text_surf = self.small_font.render(github_text, True, GITHUB_BLACK)
        text_rect = text_surf.get_rect(center=(WIDTH // 2 + 8, HEIGHT - 30))
        self.screen.blit(text_surf, text_rect)

        # Draw GitHub icon to the left
        draw_github_icon(self.screen, WIDTH // 2 - text_rect.width // 2 - 20, HEIGHT - 38, size=16)

        # Check for click on link
        mouse_pos = pygame.mouse.get_pos()
        mouse_pressed = pygame.mouse.get_pressed()
        if mouse_pressed[0] and text_rect.collidepoint(mouse_pos):
            webbrowser.open("https://github.com/ImmaGundam")

    def run(self):
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

                if self.state == "menu":
                    if self.new_game_btn.is_clicked(event):
                        self.reset_game()
                        self.state = "playing"
                    if self.exit_btn.is_clicked(event):
                        running = False

                elif self.state == "playing":
                    if event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_r:
                            self.state = "menu"
                        elif event.key == pygame.K_UP and self.direction != DOWN:
                            self.direction = UP
                        elif event.key == pygame.K_DOWN and self.direction != UP:
                            self.direction = DOWN
                        elif event.key == pygame.K_LEFT and self.direction != RIGHT:
                            self.direction = LEFT
                        elif event.key == pygame.K_RIGHT and self.direction != LEFT:
                            self.direction = RIGHT

                elif self.state == "gameover":
                    if event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_r:
                            self.state = "menu"

            if self.state == "playing":
                self.update()

            if self.state == "menu":
                self.draw_menu()
            else:
                self.draw_game()

            pygame.display.flip()
            self.clock.tick(10)

        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    game = PygameSnake()
    game.run()