"""Tetris - Classic puzzle game with enhanced visuals"""
import pygame
import random
import asyncio
import math
from utils.colors import *
from utils import db
from utils.sounds import play_sound

# Tetromino shapes
SHAPES = [
    [[1, 1, 1, 1]],  # I
    [[1, 1], [1, 1]],  # O
    [[1, 1, 1], [0, 1, 0]],  # T
    [[1, 1, 1], [1, 0, 0]],  # L
    [[1, 1, 1], [0, 0, 1]],  # J
    [[1, 1, 0], [0, 1, 1]],  # S
    [[0, 1, 1], [1, 1, 0]]   # Z
]

SHAPE_COLORS = [CYAN, YELLOW, PURPLE, ORANGE, BLUE, GREEN, RED]

class Tetromino:
    def __init__(self, shape_idx):
        self.shape = [row[:] for row in SHAPES[shape_idx]]
        self.color = SHAPE_COLORS[shape_idx]
        self.x = 3
        self.y = 0
        self.rotation = 0
        
    def rotate(self):
        """Rotate the tetromino"""
        self.shape = [list(row) for row in zip(*self.shape[::-1])]


class TetrisGame:
    def __init__(self, screen, player_id, player_name):
        self.screen = screen
        self.width = screen.get_width()
        self.height = screen.get_height()
        self.player_id = player_id
        self.player_name = player_name
        
        self.grid_width = 10
        self.grid_height = 20
        self.cell_size = 25
        self.grid_x = (self.width - self.grid_width * self.cell_size) // 2
        self.grid_y = 50
        
        self.grid = [[None for _ in range(self.grid_width)] for _ in range(self.grid_height)]
        self.current_piece = self.new_piece()
        self.next_piece = self.new_piece()
        
        self.score = 0
        self.lines = 0
        self.level = 1
        self.game_over = False
        
        self.fall_speed = 500  # milliseconds
        self.last_fall = pygame.time.get_ticks()
        
        self.particles = []
        
    def new_piece(self):
        return Tetromino(random.randint(0, len(SHAPES) - 1))
        
    def valid_move(self, piece, dx=0, dy=0, shape=None):
        if shape is None:
            shape = piece.shape
            
        for y, row in enumerate(shape):
            for x, cell in enumerate(row):
                if cell:
                    new_x = piece.x + x + dx
                    new_y = piece.y + y + dy
                    
                    if new_x < 0 or new_x >= self.grid_width or new_y >= self.grid_height:
                        return False
                    if new_y >= 0 and self.grid[new_y][new_x]:
                        return False
        return True
        
    def lock_piece(self):
        for y, row in enumerate(self.current_piece.shape):
            for x, cell in enumerate(row):
                if cell:
                    grid_y = self.current_piece.y + y
                    grid_x = self.current_piece.x + x
                    if grid_y >= 0:
                        self.grid[grid_y][grid_x] = self.current_piece.color
                        # Create particles
                        px = self.grid_x + grid_x * self.cell_size + self.cell_size // 2
                        py = self.grid_y + grid_y * self.cell_size + self.cell_size // 2
                        self.create_particles(px, py, self.current_piece.color)
        
        play_sound('hit')
        self.clear_lines()
        self.current_piece = self.next_piece
        self.next_piece = self.new_piece()
        
        if not self.valid_move(self.current_piece):
            self.game_over = True
            db.save_score(self.player_id, "tetris", self.score)
            play_sound('game_over')
            
    def clear_lines(self):
        lines_cleared = 0
        y = self.grid_height - 1
        
        while y >= 0:
            if all(self.grid[y]):
                # Line complete!
                lines_cleared += 1
                
                # Create explosion particles
                for x in range(self.grid_width):
                    px = self.grid_x + x * self.cell_size + self.cell_size // 2
                    py = self.grid_y + y * self.cell_size + self.cell_size // 2
                    self.create_particles(px, py, self.grid[y][x], count=10)
                
                del self.grid[y]
                self.grid.insert(0, [None for _ in range(self.grid_width)])
            else:
                y -= 1
        
        if lines_cleared > 0:
            play_sound('score')
            self.lines += lines_cleared
            self.score += [0, 100, 300, 500, 800][min(lines_cleared, 4)] * self.level
            self.level = 1 + self.lines // 10
            self.fall_speed = max(100, 500 - (self.level - 1) * 50)
            
    def create_particles(self, x, y, color, count=5):
        for _ in range(count):
            self.particles.append({
                'x': x,
                'y': y,
                'vx': random.uniform(-3, 3),
                'vy': random.uniform(-5, -1),
                'color': color,
                'life': 30,
                'gravity': 0.2
            })
            
    def handle_input(self, event):
        if event.type == pygame.KEYDOWN and not self.game_over:
            if event.key == pygame.K_LEFT:
                if self.valid_move(self.current_piece, dx=-1):
                    self.current_piece.x -= 1
                    play_sound('beep')
            elif event.key == pygame.K_RIGHT:
                if self.valid_move(self.current_piece, dx=1):
                    self.current_piece.x += 1
                    play_sound('beep')
            elif event.key == pygame.K_DOWN:
                if self.valid_move(self.current_piece, dy=1):
                    self.current_piece.y += 1
                    self.score += 1
            elif event.key == pygame.K_UP or event.key == pygame.K_SPACE:
                rotated = [list(row) for row in zip(*self.current_piece.shape[::-1])]
                if self.valid_move(self.current_piece, shape=rotated):
                    self.current_piece.rotate()
                    play_sound('beep')
            elif event.key == pygame.K_r and self.game_over:
                self.__init__(self.screen, self.player_id, self.player_name)
                
    def update(self):
        if self.game_over:
            # Update particles only
            for p in self.particles[:]:
                p['vy'] += p['gravity']
                p['x'] += p['vx']
                p['y'] += p['vy']
                p['life'] -= 1
                if p['life'] <= 0:
                    self.particles.remove(p)
            return
            
        # Automatic falling
        now = pygame.time.get_ticks()
        if now - self.last_fall > self.fall_speed:
            if self.valid_move(self.current_piece, dy=1):
                self.current_piece.y += 1
            else:
                self.lock_piece()
            self.last_fall = now
            
        # Update particles
        for p in self.particles[:]:
            p['vy'] += p['gravity']
            p['x'] += p['vx']
            p['y'] += p['vy']
            p['life'] -= 1
            if p['life'] <= 0:
                self.particles.remove(p)
                
    def draw(self):
        # Gradient background
        for y in range(self.height):
            blend = y / self.height
            r = int(BG_DARK[0] * (1 - blend) + 25 * blend)
            g = int(BG_DARK[1] * (1 - blend) + 25 * blend)
            b = int(BG_DARK[2] * (1 - blend) + 50 * blend)
            pygame.draw.line(self.screen, (r, g, b), (0, y), (self.width, y))
        
        # Draw grid background
        grid_bg = pygame.Surface((self.grid_width * self.cell_size, self.grid_height * self.cell_size), pygame.SRCALPHA)
        grid_bg.fill((20, 20, 40, 180))
        self.screen.blit(grid_bg, (self.grid_x, self.grid_y))
        
        # Draw grid lines
        for x in range(self.grid_width + 1):
            pygame.draw.line(self.screen, (50, 50, 70), 
                           (self.grid_x + x * self.cell_size, self.grid_y),
                           (self.grid_x + x * self.cell_size, self.grid_y + self.grid_height * self.cell_size))
        for y in range(self.grid_height + 1):
            pygame.draw.line(self.screen, (50, 50, 70),
                           (self.grid_x, self.grid_y + y * self.cell_size),
                           (self.grid_x + self.grid_width * self.cell_size, self.grid_y + y * self.cell_size))
        
        # Draw locked pieces
        for y, row in enumerate(self.grid):
            for x, color in enumerate(row):
                if color:
                    self.draw_block(x, y, color)
        
        # Draw current piece
        for y, row in enumerate(self.current_piece.shape):
            for x, cell in enumerate(row):
                if cell:
                    self.draw_block(self.current_piece.x + x, self.current_piece.y + y, self.current_piece.color, glow=True)
        
        # Draw particles
        for p in self.particles:
            size = max(1, int(4 * (p['life'] / 30)))
            pygame.draw.circle(self.screen, p['color'], (int(p['x']), int(p['y'])), size)
        
        # HUD
        hud_font = pygame.font.Font(None, 28)
        score_text = hud_font.render(f"Score: {self.score}", True, WHITE)
        lines_text = hud_font.render(f"Lines: {self.lines}", True, WHITE)
        level_text = hud_font.render(f"Level: {self.level}", True, GLOW_YELLOW)
        player_text = hud_font.render(f"Player: {self.player_name}", True, CYAN)
        
        self.screen.blit(score_text, (20, 20))
        self.screen.blit(lines_text, (20, 50))
        self.screen.blit(level_text, (20, 80))
        self.screen.blit(player_text, (self.width - 200, 20))
        
        # Next piece preview
        next_label = hud_font.render("Next:", True, WHITE)
        self.screen.blit(next_label, (self.width - 150, 60))
        
        preview_x = self.width - 120
        preview_y = 100
        for y, row in enumerate(self.next_piece.shape):
            for x, cell in enumerate(row):
                if cell:
                    px = preview_x + x * 20
                    py = preview_y + y * 20
                    pygame.draw.rect(self.screen, self.next_piece.color, (px, py, 18, 18), border_radius=3)
                    pygame.draw.rect(self.screen, WHITE, (px, py, 18, 18), 1, border_radius=3)
        
        # High score
        high_score = db.get_high_score(self.player_id, "tetris")
        hi_text = hud_font.render(f"High: {high_score}", True, GLOW_YELLOW)
        self.screen.blit(hi_text, (self.width - 200, 50))
        
        # Leaderboard
        top_scores = db.get_top_scores("tetris", 3)
        board_font = pygame.font.Font(None, 22)
        for idx, (name, score) in enumerate(top_scores):
            entry = board_font.render(f"#{idx+1} {name}: {score}", True, WHITE)
            self.screen.blit(entry, (self.width - 200, 200 + idx*25))
        
        # Game over
        if self.game_over:
            overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 200))
            self.screen.blit(overlay, (0, 0))
            
            go_font = pygame.font.Font(None, 90)
            go_text = go_font.render("GAME OVER", True, RED)
            rect = go_text.get_rect(center=(self.width//2, self.height//2 - 60))
            self.screen.blit(go_text, rect)
            
            final_font = pygame.font.Font(None, 48)
            final_text = final_font.render(f"Final Score: {self.score}", True, GLOW_YELLOW)
            final_rect = final_text.get_rect(center=(self.width//2, self.height//2 + 10))
            self.screen.blit(final_text, final_rect)
            
            inst_font = pygame.font.Font(None, 32)
            inst_text = inst_font.render("Press R to Restart or ESC for Menu", True, WHITE)
            inst_rect = inst_text.get_rect(center=(self.width//2, self.height//2 + 70))
            self.screen.blit(inst_text, inst_rect)
            
    def draw_block(self, x, y, color, glow=False):
        px = self.grid_x + x * self.cell_size
        py = self.grid_y + y * self.cell_size
        
        if glow:
            glow_surf = pygame.Surface((self.cell_size + 6, self.cell_size + 6), pygame.SRCALPHA)
            pygame.draw.rect(glow_surf, (*color, 100), glow_surf.get_rect(), border_radius=4)
            self.screen.blit(glow_surf, (px - 3, py - 3))
        
        # 3D block effect
        pygame.draw.rect(self.screen, color, (px, py, self.cell_size - 2, self.cell_size - 2), border_radius=3)
        
        # Highlight
        highlight = tuple(min(255, c + 50) for c in color)
        pygame.draw.rect(self.screen, highlight, (px + 2, py + 2, self.cell_size - 6, self.cell_size // 3))
        
        # Shadow
        shadow = tuple(max(0, c - 50) for c in color)
        pygame.draw.rect(self.screen, shadow, (px + 2, py + self.cell_size - self.cell_size // 3 - 2, self.cell_size - 6, self.cell_size // 3))
        
        # Border
        pygame.draw.rect(self.screen, WHITE, (px, py, self.cell_size - 2, self.cell_size - 2), 2, border_radius=3)


async def run_tetris(screen, player_id, player_name):
    game = TetrisGame(screen, player_id, player_name)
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
        clock.tick(60)
        await asyncio.sleep(0)
