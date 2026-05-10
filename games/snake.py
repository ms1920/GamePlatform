"""Snake Game - COMPLETELY FIXED with better mazes and collision detection"""
import pygame
import random
import asyncio
from utils.colors import *
from utils import db
from utils.sounds import play_sound

class SnakeGame:
    """Snake game with fixed collisions and better level design"""
    
    def __init__(self, screen, player_id, player_name):
        self.screen = screen
        self.width = screen.get_width()
        self.height = screen.get_height()
        self.cell_size = 20
        self.player_id = player_id
        self.player_name = player_name
        self.level = 1
        self.particles = []
        self.reset_game()

    def reset_game(self):
        """Reset game state"""
        grid_width = self.width // self.cell_size
        grid_height = (self.height - 50) // self.cell_size
        
        start_x = (grid_width // 2) * self.cell_size
        start_y = 50 + (grid_height // 2) * self.cell_size
        
        self.snake = [(start_x, start_y)]
        self.direction = (self.cell_size, 0)
        self.next_direction = (self.cell_size, 0)
        self.score = 0
        self.game_over = False
        self.speed = 10
        self.obstacles = []
        self.walls = []
        self.bonus_food = None
        self.bonus_timer = 0
        self.current_theme = self.get_level_theme()
        self.generate_level_obstacles()
        self.food = self.spawn_food()

    def get_level_theme(self):
        """Get theme for current level"""
        themes = {
            1: {'name': 'Classic', 'bg': (15, 15, 35), 'wrap': True},
            2: {'name': 'Cross Paths', 'bg': (20, 10, 30), 'wrap': False},
            3: {'name': 'Four Rooms', 'bg': (10, 20, 30), 'wrap': False},
            4: {'name': 'Spiral', 'bg': (30, 15, 10), 'wrap': False},
            5: {'name': 'Pillars', 'bg': (10, 30, 20), 'wrap': False},
        }
        level_key = ((self.level - 1) % 5) + 1
        return themes[level_key]

    def generate_level_obstacles(self):
        """Generate BETTER obstacles with proper spacing"""
        self.obstacles = []
        self.walls = []
        theme_name = self.current_theme['name']
        cs = self.cell_size
        
        if theme_name == 'Classic':
            pass  # No obstacles
            
        elif theme_name == 'Cross Paths':
            # Vertical line (with gap in center)
            center_x = self.width // 2
            for y in range(100, 300, cs):
                self.walls.append((center_x, y))
            for y in range(500, 700, cs):
                self.walls.append((center_x, y))
            
            # Horizontal line (with gap in center)
            center_y = (self.height + 50) // 2
            for x in range(100, 400, cs):
                self.walls.append((x, center_y))
            for x in range(600, 900, cs):
                self.walls.append((x, center_y))
                
        elif theme_name == 'Four Rooms':
            # Create 4 rooms with passages
            mid_x = self.width // 2
            mid_y = (self.height + 50) // 2
            
            # Vertical divider (with gaps)
            for y in range(100, mid_y - 60, cs):
                self.walls.append((mid_x, y))
            for y in range(mid_y + 60, self.height - 50, cs):
                self.walls.append((mid_x, y))
            
            # Horizontal divider (with gaps)
            for x in range(100, mid_x - 60, cs):
                self.walls.append((x, mid_y))
            for x in range(mid_x + 60, self.width - 100, cs):
                self.walls.append((x, mid_y))
                
        elif theme_name == 'Spiral':
            # Spiral pattern from center
            layers = [
                (300, 250, 500, 350),  # Inner box
                (200, 150, 600, 450),  # Middle box
            ]
            
            for x1, y1, x2, y2 in layers:
                # Top
                for x in range(x1, x2, cs):
                    if x < x2 - 100:  # Leave opening
                        self.walls.append((x, y1))
                # Right
                for y in range(y1, y2, cs):
                    if y < y2 - 100:
                        self.walls.append((x2, y))
                # Bottom
                for x in range(x1, x2, cs):
                    if x > x1 + 100:
                        self.walls.append((x, y2))
                # Left
                for y in range(y1, y2, cs):
                    if y > y1 + 100:
                        self.walls.append((x1, y))
                        
        elif theme_name == 'Pillars':
            # Evenly spaced pillars (2x2 cells each)
            positions = [
                (200, 200), (200, 450), (200, 650),
                (500, 200), (500, 450), (500, 650),
                (800, 200), (800, 450), (800, 650),
            ]
            
            for px, py in positions:
                for dx in range(2):
                    for dy in range(2):
                        self.obstacles.append((px + dx * cs, py + dy * cs))

    def spawn_food(self):
        """Spawn food avoiding ALL obstacles and snake"""
        attempts = 0
        grid_width = self.width // self.cell_size
        grid_height = (self.height - 50) // self.cell_size
        
        # Create set of occupied positions for fast lookup
        occupied = set(self.snake + self.obstacles + self.walls)
        
        while attempts < 200:
            grid_x = random.randint(2, grid_width - 3)  # Safety margin
            grid_y = random.randint(2, grid_height - 3)
            
            x = grid_x * self.cell_size
            y = 50 + grid_y * self.cell_size
            
            # Check if position is clear and has clearance around it
            if (x, y) not in occupied:
                # Check surrounding cells for safety
                clear = True
                for dx in [-self.cell_size, 0, self.cell_size]:
                    for dy in [-self.cell_size, 0, self.cell_size]:
                        if (x + dx, y + dy) in occupied:
                            clear = False
                            break
                    if not clear:
                        break
                
                if clear:
                    return (x, y)
            
            attempts += 1
        
        # Fallback: find any clear spot
        for grid_x in range(2, grid_width - 2):
            for grid_y in range(2, grid_height - 2):
                x = grid_x * self.cell_size
                y = 50 + grid_y * self.cell_size
                if (x, y) not in occupied:
                    return (x, y)
        
        return (self.width // 2, self.height // 2)

    def spawn_bonus_food(self):
        """Spawn special bonus food"""
        if self.bonus_food is None and random.random() < 0.15:
            self.bonus_food = self.spawn_food()
            self.bonus_timer = 150
            play_sound('powerup')

    def advance_level(self):
        """Advance to next level"""
        self.level += 1
        self.speed = min(20, self.speed + 1)
        self.current_theme = self.get_level_theme()
        self.obstacles = []
        self.walls = []
        self.generate_level_obstacles()
        self.food = self.spawn_food()
        self.bonus_food = None
        self.bonus_timer = 0
        self.create_particle(self.width // 2, self.height // 2, GLOW_YELLOW, 30)
        play_sound('score')

    def create_particle(self, x, y, color, count=5):
        """Create particle effect"""
        for _ in range(count):
            self.particles.append({
                'x': x,
                'y': y,
                'vx': random.uniform(-3, 3),
                'vy': random.uniform(-3, 3),
                'color': color,
                'life': 30
            })

    def handle_input(self, event):
        """Handle keyboard input"""
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP and self.direction != (0, self.cell_size):
                self.next_direction = (0, -self.cell_size)
            elif event.key == pygame.K_DOWN and self.direction != (0, -self.cell_size):
                self.next_direction = (0, self.cell_size)
            elif event.key == pygame.K_LEFT and self.direction != (self.cell_size, 0):
                self.next_direction = (-self.cell_size, 0)
            elif event.key == pygame.K_RIGHT and self.direction != (-self.cell_size, 0):
                self.next_direction = (self.cell_size, 0)
            elif event.key == pygame.K_r and self.game_over:
                self.reset_game()

    def update(self):
        """Update game state with FIXED collision detection"""
        if self.game_over:
            for p in self.particles[:]:
                p['x'] += p['vx']
                p['y'] += p['vy']
                p['life'] -= 1
                if p['life'] <= 0:
                    self.particles.remove(p)
            return
        
        self.direction = self.next_direction
        head_x, head_y = self.snake[0]
        new_head = (head_x + self.direction[0], head_y + self.direction[1])
        
        # Wrap around for Classic mode
        if self.current_theme['wrap']:
            new_x, new_y = new_head
            if new_x < 0:
                new_x = self.width - self.cell_size
            elif new_x >= self.width:
                new_x = 0
            if new_y < 50:
                new_y = self.height - self.cell_size
            elif new_y >= self.height:
                new_y = 50
            new_head = (new_x, new_y)
        else:
            # Check wall collision
            if (new_head[0] < 0 or new_head[0] >= self.width or
                new_head[1] < 50 or new_head[1] >= self.height):
                self.game_over = True
                db.save_score(self.player_id, "snake", self.score)
                self.create_particle(head_x, head_y, RED, 20)
                play_sound('game_over')
                return
        
        # Check self collision
        if new_head in self.snake:
            self.game_over = True
            db.save_score(self.player_id, "snake", self.score)
            self.create_particle(new_head[0], new_head[1], RED, 20)
            play_sound('game_over')
            return
        
        # FIXED: Check obstacle collision (exact position match only)
        if new_head in self.obstacles or new_head in self.walls:
            self.game_over = True
            db.save_score(self.player_id, "snake", self.score)
            self.create_particle(new_head[0], new_head[1], RED, 20)
            play_sound('game_over')
            return
        
        self.snake.insert(0, new_head)
        
        # Check food collision
        ate_food = False
        if new_head == self.food:
            self.score += 10
            ate_food = True
            self.create_particle(self.food[0] + self.cell_size//2, 
                               self.food[1] + self.cell_size//2, GLOW_YELLOW, 10)
            play_sound('score')
            
            if len(self.snake) % 5 == 0:
                self.advance_level()
            else:
                self.food = self.spawn_food()
                self.spawn_bonus_food()
        
        # Check bonus food
        if self.bonus_food and new_head == self.bonus_food:
            self.score += 25
            ate_food = True
            self.create_particle(self.bonus_food[0] + self.cell_size//2, 
                               self.bonus_food[1] + self.cell_size//2, GOLD, 15)
            play_sound('powerup')
            self.bonus_food = None
            self.bonus_timer = 0
        
        if not ate_food:
            self.snake.pop()
        
        if self.bonus_food:
            self.bonus_timer -= 1
            if self.bonus_timer <= 0:
                self.bonus_food = None
        
        for p in self.particles[:]:
            p['x'] += p['vx']
            p['y'] += p['vy']
            p['life'] -= 1
            if p['life'] <= 0:
                self.particles.remove(p)

    def draw(self):
        """Draw the game"""
        self.screen.fill(self.current_theme['bg'])
        
        # Particles
        for p in self.particles:
            size = max(1, int(3 * (p['life'] / 30)))
            pygame.draw.circle(self.screen, p['color'], (int(p['x']), int(p['y'])), size)
        
        # Walls (gray bricks)
        for wx, wy in self.walls:
            pygame.draw.rect(self.screen, (80, 80, 90), (wx, wy, self.cell_size, self.cell_size))
            pygame.draw.rect(self.screen, (100, 100, 110), (wx, wy, self.cell_size, self.cell_size), 2)
        
        # Obstacles (colorful)
        for ox, oy in self.obstacles:
            pygame.draw.rect(self.screen, MAGENTA, (ox, oy, self.cell_size, self.cell_size), border_radius=3)
            pygame.draw.rect(self.screen, NEON_PINK, (ox, oy, self.cell_size, self.cell_size), 2, border_radius=3)
        
        # Snake
        for i, (sx, sy) in enumerate(self.snake):
            if i == 0:
                pygame.draw.rect(self.screen, SNAKE_HEAD, (sx, sy, self.cell_size, self.cell_size), 0, border_radius=5)
                pygame.draw.rect(self.screen, NEON_GREEN, (sx, sy, self.cell_size, self.cell_size), 2, border_radius=5)
                pygame.draw.circle(self.screen, WHITE, (sx + 6, sy + 6), 3)
                pygame.draw.circle(self.screen, WHITE, (sx + 14, sy + 6), 3)
                pygame.draw.circle(self.screen, BLACK, (sx + 7, sy + 7), 1)
                pygame.draw.circle(self.screen, BLACK, (sx + 15, sy + 7), 1)
            else:
                pygame.draw.rect(self.screen, SNAKE_GREEN, (sx, sy, self.cell_size, self.cell_size), 0, border_radius=3)
                pygame.draw.rect(self.screen, DARK_GRAY, (sx, sy, self.cell_size, self.cell_size), 1, border_radius=3)
        
        # Food
        pygame.draw.circle(self.screen, FOOD_RED, 
                          (self.food[0] + self.cell_size // 2, self.food[1] + self.cell_size // 2),
                          self.cell_size // 2)
        pygame.draw.circle(self.screen, WHITE, 
                          (self.food[0] + self.cell_size // 2, self.food[1] + self.cell_size // 2),
                          self.cell_size // 2, 1)
        
        # Bonus food
        if self.bonus_food:
            pygame.draw.circle(self.screen, GOLD,
                             (self.bonus_food[0] + self.cell_size // 2, 
                              self.bonus_food[1] + self.cell_size // 2),
                             self.cell_size // 2 + 2)
            pygame.draw.circle(self.screen, GLOW_YELLOW,
                             (self.bonus_food[0] + self.cell_size // 2, 
                              self.bonus_food[1] + self.cell_size // 2),
                             self.cell_size // 2)
            timer_font = pygame.font.Font(None, 16)
            timer_text = timer_font.render(str(self.bonus_timer // 10), True, BLACK)
            self.screen.blit(timer_text, (self.bonus_food[0] + 6, self.bonus_food[1] + 6))
        
        # HUD
        panel_rect = pygame.Rect(0, 0, self.width, 45)
        pygame.draw.rect(self.screen, (0, 0, 0, 150), panel_rect)
        pygame.draw.line(self.screen, NEON_BLUE, (0, 45), (self.width, 45), 2)
        
        font = pygame.font.Font(None, 28)
        theme_text = font.render(f"Level {self.level}: {self.current_theme['name']}", True, GLOW_YELLOW)
        score_text = font.render(f"Score: {self.score}", True, WHITE)
        length_text = font.render(f"Length: {len(self.snake)}", True, NEON_GREEN)
        
        self.screen.blit(theme_text, (10, 12))
        self.screen.blit(score_text, (300, 12))
        self.screen.blit(length_text, (500, 12))
        
        high_score = db.get_high_score(self.player_id, "snake")
        hi_text = font.render(f"High: {high_score}", True, CYAN)
        self.screen.blit(hi_text, (700, 12))
        
        # Game over
        if self.game_over:
            overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 180))
            self.screen.blit(overlay, (0, 0))
            
            go_font = pygame.font.Font(None, 90)
            go_text = go_font.render("GAME OVER", True, RED)
            rect = go_text.get_rect(center=(self.width//2, self.height//2 - 50))
            self.screen.blit(go_text, rect)
            
            final_font = pygame.font.Font(None, 48)
            final_text = final_font.render(f"Final Score: {self.score}", True, GLOW_YELLOW)
            final_rect = final_text.get_rect(center=(self.width//2, self.height//2 + 20))
            self.screen.blit(final_text, final_rect)
            
            level_text = final_font.render(f"Level Reached: {self.level}", True, WHITE)
            level_rect = level_text.get_rect(center=(self.width//2, self.height//2 + 70))
            self.screen.blit(level_text, level_rect)
            
            restart_font = pygame.font.Font(None, 32)
            restart_text = restart_font.render("Press R to Restart or ESC for Menu", True, WHITE)
            restart_rect = restart_text.get_rect(center=(self.width//2, self.height//2 + 120))
            self.screen.blit(restart_text, restart_rect)


async def run_snake(screen, player_id, player_name):
    """Run the snake game"""
    game = SnakeGame(screen, player_id, player_name)
    clock = pygame.time.Clock()
    running = True
    
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return "menu"
                game.handle_input(event)
        
        game.update()
        game.draw()
        pygame.display.flip()
        clock.tick(int(game.speed))
        await asyncio.sleep(0)
