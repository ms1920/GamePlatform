"""Pong Game - Table Tennis Edition"""
import pygame
import asyncio
import random
from utils.colors import *
from utils import db
from utils.sounds import play_sound

class PongGame:
    """Pong with table tennis table background"""
    
    def __init__(self, screen, player_id, player_name):
        self.screen = screen
        self.width = screen.get_width()
        self.height = screen.get_height()
        self.player_id = player_id
        self.player_name = player_name
        self.reset_game()
        
    def reset_game(self):
        """Reset game"""
        self.paddle_width = 15
        self.paddle_height = 100
        self.ball_size = 15
        
        self.paddle1_y = self.height // 2 - self.paddle_height // 2
        self.paddle2_y = self.height // 2 - self.paddle_height // 2
        self.paddle_speed = 8
        
        self.ball_x = self.width // 2
        self.ball_y = self.height // 2
        self.ball_dx = random.choice([-5, 5])
        self.ball_dy = random.choice([-3, 3])
        
        self.score1 = 0
        self.score2 = 0
        self.game_over = False
        self.particles = []
        
    def draw_table_tennis_background(self):
        """Draw realistic table tennis table"""
        # Table surface (dark blue-green)
        table_color = (0, 80, 100)
        pygame.draw.rect(self.screen, table_color, (0, 0, self.width, self.height))
        
        # Table edges/borders (lighter)
        border_color = (255, 255, 255)
        pygame.draw.rect(self.screen, border_color, (0, 0, self.width, self.height), 5)
        
        # Center net/line
        net_color = (255, 255, 255)
        net_width = 4
        pygame.draw.line(self.screen, net_color, 
                        (self.width // 2, 0), 
                        (self.width // 2, self.height), net_width)
        
        # Net posts (top and bottom)
        for y in [0, self.height - 20]:
            pygame.draw.rect(self.screen, (200, 200, 200), 
                           (self.width // 2 - 8, y, 16, 20))
        
        # Side lines (service zones)
        line_color = (200, 220, 230)
        pygame.draw.line(self.screen, line_color, (0, self.height // 2), (self.width, self.height // 2), 2)
        
        # Corner markers
        marker_size = 10
        for x in [20, self.width - 20]:
            for y in [20, self.height - 20]:
                pygame.draw.circle(self.screen, line_color, (x, y), marker_size, 2)
        
        # Table shine/gloss effect
        shine = pygame.Surface((self.width, self.height // 3), pygame.SRCALPHA)
        for i in range(shine.get_height()):
            alpha = int(30 * (1 - i / shine.get_height()))
            pygame.draw.line(shine, (255, 255, 255, alpha), (0, i), (self.width, i))
        self.screen.blit(shine, (0, 0))
        
    def handle_input(self, keys):
        """Handle paddle movement"""
        if keys[pygame.K_w] and self.paddle1_y > 0:
            self.paddle1_y -= self.paddle_speed
        if keys[pygame.K_s] and self.paddle1_y < self.height - self.paddle_height:
            self.paddle1_y += self.paddle_speed
        if keys[pygame.K_UP] and self.paddle2_y > 0:
            self.paddle2_y -= self.paddle_speed
        if keys[pygame.K_DOWN] and self.paddle2_y < self.height - self.paddle_height:
            self.paddle2_y += self.paddle_speed
            
    def update(self):
        """Update game logic"""
        if self.game_over:
            for p in self.particles[:]:
                p['x'] += p['vx']
                p['y'] += p['vy']
                p['life'] -= 1
                if p['life'] <= 0:
                    self.particles.remove(p)
            return
            
        # Ball movement
        self.ball_x += self.ball_dx
        self.ball_y += self.ball_dy
        
        # Ball collision with top/bottom
        if self.ball_y <= 0 or self.ball_y >= self.height - self.ball_size:
            self.ball_dy *= -1
            play_sound('menu_hover')
            self.create_particles(self.ball_x, self.ball_y, WHITE)
            
        # Paddle 1 collision
        if (self.ball_x <= 30 and 
            self.paddle1_y <= self.ball_y <= self.paddle1_y + self.paddle_height):
            self.ball_dx = abs(self.ball_dx)
            offset = (self.ball_y - (self.paddle1_y + self.paddle_height / 2)) / (self.paddle_height / 2)
            self.ball_dy = offset * 5
            play_sound('score')
            self.create_particles(self.ball_x, self.ball_y, NEON_BLUE)
            
        # Paddle 2 collision
        if (self.ball_x >= self.width - 30 and 
            self.paddle2_y <= self.ball_y <= self.paddle2_y + self.paddle_height):
            self.ball_dx = -abs(self.ball_dx)
            offset = (self.ball_y - (self.paddle2_y + self.paddle_height / 2)) / (self.paddle_height / 2)
            self.ball_dy = offset * 5
            play_sound('score')
            self.create_particles(self.ball_x, self.ball_y, NEON_PINK)
            
        # Scoring
        if self.ball_x < 0:
            self.score2 += 1
            play_sound('game_over')
            self.create_particles(self.width // 2, self.height // 2, GOLD, 20)
            if self.score2 >= 5:
                self.game_over = True
                db.save_score(self.player_id, "pong", self.score1)
            else:
                self.ball_x = self.width // 2
                self.ball_y = self.height // 2
                self.ball_dx = random.choice([-5, 5])
                self.ball_dy = random.choice([-3, 3])
                
        if self.ball_x > self.width:
            self.score1 += 1
            play_sound('game_over')
            self.create_particles(self.width // 2, self.height // 2, GOLD, 20)
            if self.score1 >= 5:
                self.game_over = True
                db.save_score(self.player_id, "pong", self.score1)
            else:
                self.ball_x = self.width // 2
                self.ball_y = self.height // 2
                self.ball_dx = random.choice([-5, 5])
                self.ball_dy = random.choice([-3, 3])
                
        # Update particles
        for p in self.particles[:]:
            p['x'] += p['vx']
            p['y'] += p['vy']
            p['life'] -= 1
            if p['life'] <= 0:
                self.particles.remove(p)
                
    def create_particles(self, x, y, color, count=5):
        """Create particle effects"""
        for _ in range(count):
            self.particles.append({
                'x': x,
                'y': y,
                'vx': random.uniform(-3, 3),
                'vy': random.uniform(-3, 3),
                'color': color,
                'life': 30
            })
            
    def draw(self):
        """Draw game"""
        # Draw table tennis background
        self.draw_table_tennis_background()
        
        # Particles
        for p in self.particles:
            size = max(1, int(3 * (p['life'] / 30)))
            pygame.draw.circle(self.screen, p['color'], (int(p['x']), int(p['y'])), size)
        
        # Paddles (with 3D effect)
        # Paddle 1 (left)
        paddle1_rect = pygame.Rect(15, self.paddle1_y, self.paddle_width, self.paddle_height)
        pygame.draw.rect(self.screen, (200, 50, 50), paddle1_rect, border_radius=5)
        pygame.draw.rect(self.screen, (255, 100, 100), paddle1_rect, 3, border_radius=5)
        # Highlight
        pygame.draw.rect(self.screen, (255, 150, 150), 
                        (17, self.paddle1_y + 5, self.paddle_width - 4, 30), border_radius=3)
        
        # Paddle 2 (right)
        paddle2_rect = pygame.Rect(self.width - 30, self.paddle2_y, self.paddle_width, self.paddle_height)
        pygame.draw.rect(self.screen, (50, 50, 200), paddle2_rect, border_radius=5)
        pygame.draw.rect(self.screen, (100, 100, 255), paddle2_rect, 3, border_radius=5)
        # Highlight
        pygame.draw.rect(self.screen, (150, 150, 255), 
                        (self.width - 28, self.paddle2_y + 5, self.paddle_width - 4, 30), border_radius=3)
        
        # Ball (ping pong ball with shine)
        pygame.draw.circle(self.screen, (255, 255, 255), (int(self.ball_x), int(self.ball_y)), self.ball_size)
        pygame.draw.circle(self.screen, (200, 200, 200), (int(self.ball_x), int(self.ball_y)), self.ball_size, 2)
        # Ball shine
        pygame.draw.circle(self.screen, (255, 255, 255), 
                          (int(self.ball_x - 3), int(self.ball_y - 3)), 4)
        
        # Score display
        font = pygame.font.Font(None, 72)
        score1_text = font.render(str(self.score1), True, (255, 150, 150))
        score2_text = font.render(str(self.score2), True, (150, 150, 255))
        self.screen.blit(score1_text, (self.width // 4, 30))
        self.screen.blit(score2_text, (3 * self.width // 4, 30))
        
        # Player labels
        label_font = pygame.font.Font(None, 24)
        p1_label = label_font.render("Player 1 (W/S)", True, TEXT_PRIMARY)
        p2_label = label_font.render("Player 2 (↑/↓)", True, TEXT_PRIMARY)
        self.screen.blit(p1_label, (20, self.height - 30))
        self.screen.blit(p2_label, (self.width - 180, self.height - 30))
        
        # Game over
        if self.game_over:
            overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 180))
            self.screen.blit(overlay, (0, 0))
            
            winner = "Player 1" if self.score1 >= 5 else "Player 2"
            winner_color = (255, 150, 150) if self.score1 >= 5 else (150, 150, 255)
            
            go_font = pygame.font.Font(None, 80)
            winner_text = go_font.render(f"{winner} Wins!", True, winner_color)
            rect = winner_text.get_rect(center=(self.width//2, self.height//2 - 50))
            self.screen.blit(winner_text, rect)
            
            score_font = pygame.font.Font(None, 48)
            final_score = score_font.render(f"Final Score: {self.score1} - {self.score2}", True, WHITE)
            score_rect = final_score.get_rect(center=(self.width//2, self.height//2 + 20))
            self.screen.blit(final_score, score_rect)
            
            restart_font = pygame.font.Font(None, 32)
            restart_text = restart_font.render("Press R to Restart or ESC for Menu", True, TEXT_SECONDARY)
            restart_rect = restart_text.get_rect(center=(self.width//2, self.height//2 + 80))
            self.screen.blit(restart_text, restart_rect)


async def run_pong(screen, player_id, player_name):
    """Run pong game"""
    game = PongGame(screen, player_id, player_name)
    clock = pygame.time.Clock()
    running = True
    
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return "menu"
                elif event.key == pygame.K_r and game.game_over:
                    game.reset_game()
                    
        keys = pygame.key.get_pressed()
        game.handle_input(keys)
        game.update()
        game.draw()
        
        pygame.display.flip()
        clock.tick(60)
        await asyncio.sleep(0)
