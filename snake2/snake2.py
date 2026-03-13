import pygame
import random
import sys

# Initialize pygame
pygame.init()

# Get actual screen dimensions
info = pygame.display.Info()
WIDTH, HEIGHT = info.current_w, info.current_h
CELL_SIZE = 20
GRID_WIDTH = WIDTH // CELL_SIZE
GRID_HEIGHT = HEIGHT // CELL_SIZE

# Windowed fallback size
WINDOWED_SIZE = (800, 600)

# Colors
BLACK = (10, 10, 20)
DARK_BLUE = (20, 30, 60)
GREEN = (50, 205, 50)
LIGHT_GREEN = (100, 255, 100)
RED = (255, 80, 80)
GOLD = (255, 215, 0)
WHITE = (255, 255, 255)
GRAY = (100, 100, 100)

# Setup screen - fullscreen
screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.FULLSCREEN)
pygame.display.set_caption("Snake 2")
clock = pygame.time.Clock()

# Fonts
font = pygame.font.Font(None, 36)
large_font = pygame.font.Font(None, 72)


class Food:
    def __init__(self):
        self.position = self.random_position()
        self.type = random.choice(['apple', 'gold', 'speed'])
        self.timer = 0
        self.duration = 500

    def random_position(self):
        return (random.randint(0, GRID_WIDTH - 1) * CELL_SIZE,
                random.randint(0, GRID_HEIGHT - 1) * CELL_SIZE)

    def draw(self, surface):
        x, y = self.position
        center = (x + CELL_SIZE // 2, y + CELL_SIZE // 2)

        if self.type == 'apple':
            pygame.draw.circle(surface, RED, center, CELL_SIZE // 2 - 2)
            pygame.draw.circle(surface, LIGHT_GREEN, (center[0], center[1] - 5), 4)
        elif self.type == 'gold':
            pygame.draw.circle(surface, GOLD, center, CELL_SIZE // 2 - 2)
            pygame.draw.circle(surface, WHITE, center, CELL_SIZE // 4, 1)
        elif self.type == 'speed':
            pygame.draw.polygon(surface, (0, 200, 255), [
                (center[0], center[1] - 8),
                (center[0] + 6, center[1] + 4),
                (center[0] - 6, center[1] + 4)
            ])

    def update(self):
        self.timer += 1
        if self.timer >= self.duration:
            self.position = self.random_position()
            self.type = random.choice(['apple', 'gold', 'speed'])
            self.timer = 0


class Snake:
    def __init__(self):
        self.positions = [(GRID_WIDTH // 2 * CELL_SIZE, GRID_HEIGHT // 2 * CELL_SIZE)]
        self.direction = (CELL_SIZE, 0)
        self.length = 1
        self.growing = False
        self.speed_boost = False
        self.speed_timer = 0
        self.score = 0

    @property
    def head(self):
        return self.positions[0]

    def move(self):
        head_x, head_y = self.head
        dir_x, dir_y = self.direction
        new_head = (head_x + dir_x, head_y + dir_y)

        # Wall wrapping
        if new_head[0] >= WIDTH:
            new_head = (0, new_head[1])
        elif new_head[0] < 0:
            new_head = (WIDTH - CELL_SIZE, new_head[1])
        elif new_head[1] >= HEIGHT:
            new_head = (new_head[0], 0)
        elif new_head[1] < 0:
            new_head = (new_head[0], HEIGHT - CELL_SIZE)

        # Self collision check
        if new_head in self.positions[1:]:
            return False

        self.positions.insert(0, new_head)

        if not self.growing:
            self.positions.pop()
        else:
            self.growing = False
            self.length += 1

        # Handle speed boost timer
        if self.speed_boost:
            self.speed_timer -= 1
            if self.speed_timer <= 0:
                self.speed_boost = False

        return True

    def draw(self, surface):
        for i, pos in enumerate(self.positions):
            color = LIGHT_GREEN if i == 0 else GREEN
            pygame.draw.rect(surface, color,
                             (pos[0] + 1, pos[1] + 1, CELL_SIZE - 2, CELL_SIZE - 2))
            if i == 0:
                pygame.draw.rect(surface, WHITE,
                                 (pos[0] + 4, pos[1] + 4, 4, 4))
                pygame.draw.rect(surface, WHITE,
                                 (pos[0] + 12, pos[1] + 4, 4, 4))

    def change_direction(self, dx, dy):
        if (dx, dy) != (-self.direction[0], -self.direction[1]):
            self.direction = (dx * CELL_SIZE, dy * CELL_SIZE)


class Game:
    def __init__(self):
        self.snake = Snake()
        self.food = Food()
        self.game_over = False
        self.paused = False
        self.paused_time = 0
        self.fullscreen = True  # track fullscreen state

    def toggle_fullscreen(self):
        global screen, WIDTH, HEIGHT, GRID_WIDTH, GRID_HEIGHT, info
        # Toggle between fullscreen and windowed WINDOWED_SIZE
        if self.fullscreen:
            WIDTH, HEIGHT = WINDOWED_SIZE
            screen = pygame.display.set_mode((WIDTH, HEIGHT))
            self.fullscreen = False
        else:
            info = pygame.display.Info()
            WIDTH, HEIGHT = info.current_w, info.current_h
            screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.FULLSCREEN)
            self.fullscreen = True

        # Recompute grid dimensions after resize
        GRID_WIDTH = WIDTH // CELL_SIZE
        GRID_HEIGHT = HEIGHT // CELL_SIZE

    def handle_input(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return False
                # F11 toggles windowed/fullscreen
                if event.key == pygame.K_F11:
                    self.toggle_fullscreen()
                if self.game_over:
                    if event.key == pygame.K_r:
                        self.__init__()
                    elif event.key == pygame.K_q:
                        return False
                elif self.paused:
                    if event.key == pygame.K_p:
                        self.paused = False
                else:
                    if event.key == pygame.K_UP:
                        self.snake.change_direction(0, -1)
                    elif event.key == pygame.K_DOWN:
                        self.snake.change_direction(0, 1)
                    elif event.key == pygame.K_LEFT:
                        self.snake.change_direction(-1, 0)
                    elif event.key == pygame.K_RIGHT:
                        self.snake.change_direction(1, 0)
                    elif event.key == pygame.K_p:
                        self.paused = True

        return True

    def update(self):
        if self.game_over or self.paused:
            return

        # Speed based on food type
        if self.snake.speed_boost:
            speed = 25
        else:
            speed = 10

        # Move snake
        if not self.snake.move():
            self.game_over = True
            return

        # Check food collision
        if self.snake.head == self.food.position:
            self.snake.growing = True
            self.snake.length += 1

            if self.food.type == 'apple':
                self.snake.score += 10
            elif self.food.type == 'gold':
                self.snake.score += 50
            elif self.food.type == 'speed':
                self.snake.speed_boost = True
                self.snake.speed_timer = 100
                self.snake.score += 20

            # Spawn new food
            self.food = Food()
            # Make sure food doesn't spawn on snake
            while self.food.position in self.snake.positions:
                self.food = Food()

        # Update food timer
        self.food.update()

    def draw(self):
        screen.fill(BLACK)

        # Draw grid
        for x in range(0, WIDTH, CELL_SIZE):
            pygame.draw.line(screen, DARK_BLUE, (x, 0), (x, HEIGHT))
        for y in range(0, HEIGHT, CELL_SIZE):
            pygame.draw.line(screen, DARK_BLUE, (0, y), (WIDTH, y))

        # Draw food
        self.food.draw(screen)

        # Draw snake
        self.snake.draw(screen)

        # Draw score
        score_text = font.render(f"Score: {self.snake.score}", True, WHITE)
        screen.blit(score_text, (10, 10))

        # Draw speed boost indicator
        if self.snake.speed_boost:
            boost_text = font.render("SPEED BOOST!", True, (0, 200, 255))
            screen.blit(boost_text, (WIDTH - 180, 10))

        # Draw game over
        if self.game_over:
            overlay = pygame.Surface((WIDTH, HEIGHT))
            overlay.set_alpha(180)
            overlay.fill(BLACK)
            screen.blit(overlay, (0, 0))

            game_over_text = large_font.render("GAME OVER", True, RED)
            score_text_final = font.render(f"Final Score: {self.snake.score}", True, WHITE)
            restart_text = font.render("Press R to Restart or Q to Quit", True, GRAY)

            screen.blit(game_over_text,
                        (WIDTH // 2 - game_over_text.get_width() // 2, HEIGHT // 2 - 60))
            screen.blit(score_text_final,
                        (WIDTH // 2 - score_text_final.get_width() // 2, HEIGHT // 2))
            screen.blit(restart_text,
                        (WIDTH // 2 - restart_text.get_width() // 2, HEIGHT // 2 + 50))

        # Draw paused
        if self.paused:
            overlay = pygame.Surface((WIDTH, HEIGHT))
            overlay.set_alpha(150)
            overlay.fill(BLACK)
            screen.blit(overlay, (0, 0))

            paused_text = large_font.render("PAUSED", True, WHITE)
            resume_text = font.render("Press P to Resume", True, GRAY)

            screen.blit(paused_text,
                        (WIDTH // 2 - paused_text.get_width() // 2, HEIGHT // 2 - 30))
            screen.blit(resume_text,
                        (WIDTH // 2 - resume_text.get_width() // 2, HEIGHT // 2 + 30))

        pygame.display.flip()

    def run(self):
        running = True
        while running:
            running = self.handle_input()
            self.update()

            if self.snake.speed_boost:
                speed = 25
            else:
                speed = 10

            self.draw()
            clock.tick(speed)

        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    game = Game()
    game.run()