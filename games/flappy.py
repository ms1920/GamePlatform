"""Flappy Bird Style Game - Enhanced with amazing graphics"""
import pygame
import random
import asyncio
import math
from utils.colors import *
from utils import db
from utils.sounds import play_sound

class Bird:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.velocity = 0
        self.gravity = 0.5
        self.jump_strength = -9
        self.rotation = 0
        self.size = 20
        self.trail = []
        
    def jump(self):
        self.velocity = self.jump_strength
        play_sound('beep')
        
    def update(self):
        self.velocity += self.gravity
        self.y += self.velocity
        
        # Rotation based on velocity
        self.rotation = max(-30, min(30, -self.velocity * 3))
        
        # Trail effect
        self.trail.append((self.x, self.y))
        if len(self.trail) > 10:
            self.trail.pop(0)
            
    def draw(self, screen):
        # Draw trail
        for i, (tx, ty) in enumerate(self.trail):
            alpha = int(255 * (i / len(self.trail)))
            size = int(self.size * (i / len(self.trail)))
            trail_surf = pygame.Surface((size*2, size*2), pygame.SRCALPHA)
            pygame.draw.circle(trail_surf, (GLOW_YELLOW[0], GLOW_YELLOW[1], GLOW_YELLOW[2], alpha), (size, size), size)
            screen.blit(trail_surf, (int(tx) - size, int(ty) - size))
        
        # Draw bird with glow
        glow_surf = pygame.Surface((self.size*4, self.size*4), pygame.SRCALPHA)
        pygame.draw.circle(glow_surf, (GLOW_YELLOW[0], GLOW_YELLOW[1], GLOW_YELLOW[2], 80), (self.size*2, self.size*2), self.size*2)
        screen.blit(glow_surf, (int(self.x) - self.size*2, int(self.y) - self.size*2))
        
        # Main bird
        pygame.draw.circle(screen, GLOW_YELLOW, (int(self.x), int(self.y)), self.size)
        pygame.draw.circle(screen, ORANGE, (int(self.x), int(self.y)), self.size, 3)
        
        # Eye
        eye_x = int(self.x + 8)
        eye_y = int(self.y - 3)
        pygame.draw.circle(screen, WHITE, (eye_x, eye_y), 5)
        pygame.draw.circle(screen, BLACK, (eye_x + 2, eye_y), 3)
        
        # Beak
        beak_points = [
            (int(self.x + self.size), int(self.y)),
            (int(self.x + self.size + 8), int(self.y - 3)),
            (int(self.x + self.size + 8), int(self.y + 3))
        ]
        pygame.draw.polygon(screen, ORANGE, beak_points)


class Pipe:
    def __init__(self, x, gap_y, gap_size):
        self.x = x
        self.gap_y = gap_y
        self.gap_size = gap_size
        self.width = 60
        self.speed = 3
        self.passed = False
        self.pulse = 0
        
    def update(self):
        self.x -= self.speed
        self.pulse = (self.pulse + 0.1) % (2 * 3.14159)
        
    def draw(self, screen, height):
        # Top pipe
        top_height = self.gap_y - self.gap_size // 2
        
        # Gradient pipes
        for y in range(top_height):
            blend = y / max(1, top_height)
            r = int(NEON_GREEN[0] * (1 - blend * 0.3))
            g = int(NEON_GREEN[1] * (1 - blend * 0.3))
            b = int(NEON_GREEN[2] * (1 - blend * 0.3))
            pygame.draw.line(screen, (r, g, b), (self.x, y), (self.x + self.width, y))
        
        # Top pipe cap
        cap_height = 20
        pygame.draw.rect(screen, NEON_GREEN, (self.x - 5, top_height - cap_height, self.width + 10, cap_height))
        pygame.draw.rect(screen, WHITE, (self.x - 5, top_height - cap_height, self.width + 10, cap_height), 3)
        
        # Bottom pipe
        bottom_y = self.gap_y + self.gap_size // 2
        bottom_height = height - bottom_y
        
        for y in range(bottom_height):
            blend = y / max(1, bottom_height)
            r = int(NEON_GREEN[0] * (1 - blend * 0.3))
            g = int(NEON_GREEN[1] * (1 - blend * 0.3))
            b = int(NEON_GREEN[2] * (1 - blend * 0.3))
            pygame.draw.line(screen, (r, g, b), (self.x, bottom_y + y), (self.x + self.width, bottom_y + y))
        
        # Bottom pipe cap
        pygame.draw.rect(screen, NEON_GREEN, (self.x - 5, bottom_y, self.width + 10, cap_height))
        pygame.draw.rect(screen, WHITE, (self.x - 5, bottom_y, self.width + 10, cap_height), 3)
        
        # Pulsing glow on edges
        pulse_alpha = int(100 + 50 * math.sin(self.pulse))
        
        # Top glow
        glow_surf = pygame.Surface((self.width, 20), pygame.SRCALPHA)
        glow_surf.fill((NEON_GREEN[0], NEON_GREEN[1], NEON_GREEN[2], pulse_alpha))
        screen.blit(glow_surf, (self.x, top_height - 10))
        
        # Bottom glow
        screen.blit(glow_surf, (self.x, bottom_y))
        
    def collides_with(self, bird):
        bird_rect = pygame.Rect(bird.x - bird.size, bird.y - bird.size, bird.size * 2, bird.size * 2)
        
        # Check top pipe
        top_rect = pygame.Rect(self.x, 0, self.width, self.gap_y - self.gap_size // 2)
        if bird_rect.colliderect(top_rect):
            return True
            
        # Check bottom pipe
        bottom_rect = pygame.Rect(self.x, self.gap_y + self.gap_size // 2, self.width, 1000)
        if bird_rect.colliderect(bottom_rect):
            return True
            
        return False


class FlappyGame:
    def __init__(self, screen, player_id, player_name):
        self.screen = screen
        self.width = screen.get_width()
        self.height = screen.get_height()
        self.player_id = player_id
        self.player_name = player_name
        
        self.bird = Bird(150, self.height // 2)
        self.pipes = []
        self.spawn_pipe()
        
        self.score = 0
        self.game_over = False
        self.started = False
        
        self.pipe_timer = 0
        self.pipe_interval = 120  # frames
        
        self.particles = []
        self.stars = [(random.randint(0, self.width), random.randint(0, self.height), 
                       random.randint(1, 3)) for _ in range(50)]
        
    def spawn_pipe(self):
        gap_y = random.randint(150, self.height - 150)
        gap_size = 180
        self.pipes.append(Pipe(self.width, gap_y, gap_size))
        
    def create_particles(self, x, y, color, count=20):
        for _ in range(count):
            self.particles.append({
                'x': x,
                'y': y,
                'vx': random.uniform(-5, 5),
                'vy': random.uniform(-5, 5),
                'color': color,
                'life': 40,
                'gravity': 0.1
            })
            
    def handle_input(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE or event.key == pygame.K_UP:
                if not self.started:
                    self.started = True
                if not self.game_over:
                    self.bird.jump()
                    self.create_particles(self.bird.x, self.bird.y, GLOW_YELLOW, 5)
            elif event.key == pygame.K_r and self.game_over:
                self.__init__(self.screen, self.player_id, self.player_name)
                
    def update(self):
        if not self.started or self.game_over:
            # Update stars and particles only
            for s in self.stars:
                pass
            for p in self.particles[:]:
                p['vy'] += p['gravity']
                p['x'] += p['vx']
                p['y'] += p['vy']
                p['life'] -= 1
                if p['life'] <= 0:
                    self.particles.remove(p)
            return
            
        self.bird.update()
        
        # Check boundaries
        if self.bird.y < 0 or self.bird.y > self.height:
            self.game_over = True
            db.save_score(self.player_id, "flappy", self.score)
            play_sound('game_over')
            self.create_particles(self.bird.x, self.bird.y, RED, 30)
            
        # Update pipes
        for pipe in self.pipes[:]:
            pipe.update()
            
            # Check collision
            if pipe.collides_with(self.bird):
                self.game_over = True
                db.save_score(self.player_id, "flappy", self.score)
                play_sound('explosion')
                self.create_particles(self.bird.x, self.bird.y, RED, 30)
                
            # Score when passing pipe
            if not pipe.passed and pipe.x + pipe.width < self.bird.x:
                pipe.passed = True
                self.score += 1
                play_sound('score')
                self.create_particles(self.bird.x, self.bird.y, NEON_GREEN, 10)
                
            # Remove off-screen pipes
            if pipe.x + pipe.width < 0:
                self.pipes.remove(pipe)
                
        # Spawn new pipes
        self.pipe_timer += 1
        if self.pipe_timer > self.pipe_interval:
            self.spawn_pipe()
            self.pipe_timer = 0
            
        # Update particles
        for p in self.particles[:]:
            p['vy'] += p['gravity']
            p['x'] += p['vx']
            p['y'] += p['vy']
            p['life'] -= 1
            if p['life'] <= 0:
                self.particles.remove(p)
                
        # Update stars (parallax)
        for i, (x, y, speed) in enumerate(self.stars):
            new_x = (x - speed * 0.5) % self.width
            self.stars[i] = (new_x, y, speed)
            
    def draw(self):
        # Gradient sky background
        for y in range(self.height):
            blend = y / self.height
            r = int(30 * (1 - blend) + 60 * blend)
            g = int(30 * (1 - blend) + 80 * blend)
            b = int(80 * (1 - blend) + 140 * blend)
            pygame.draw.line(self.screen, (r, g, b), (0, y), (self.width, y))
        
        # Draw stars
        for x, y, speed in self.stars:
            size = speed
            brightness = 150 + speed * 30
            pygame.draw.circle(self.screen, (brightness, brightness, brightness), (int(x), int(y)), size)
        
        # Draw pipes
        for pipe in self.pipes:
            pipe.draw(self.screen, self.height)
            
        # Draw particles
        for p in self.particles:
            size = max(1, int(5 * (p['life'] / 40)))
            pygame.draw.circle(self.screen, p['color'], (int(p['x']), int(p['y'])), size)
            
        # Draw bird
        self.bird.draw(self.screen)
        
        # HUD
        hud_font = pygame.font.Font(None, 72)
        score_text = hud_font.render(str(self.score), True, WHITE)
        score_rect = score_text.get_rect(center=(self.width // 2, 80))
        
        # Score shadow
        shadow = hud_font.render(str(self.score), True, BLACK)
        self.screen.blit(shadow, (score_rect.x + 3, score_rect.y + 3))
        
        # Score with glow
        for dx in [-2, -1, 0, 1, 2]:
            for dy in [-2, -1, 0, 1, 2]:
                if dx != 0 or dy != 0:
                    glow = hud_font.render(str(self.score), True, GLOW_YELLOW)
                    self.screen.blit(glow, (score_rect.x + dx, score_rect.y + dy))
        
        self.screen.blit(score_text, score_rect)
        
        # Player info
        info_font = pygame.font.Font(None, 24)
        player_text = info_font.render(f"Player: {self.player_name}", True, CYAN)
        self.screen.blit(player_text, (10, 10))
        
        high_score = db.get_high_score(self.player_id, "flappy")
        hi_text = info_font.render(f"High: {high_score}", True, GLOW_YELLOW)
        self.screen.blit(hi_text, (10, 35))
        
        # Leaderboard
        top_scores = db.get_top_scores("flappy", 3)
        board_font = pygame.font.Font(None, 22)
        for idx, (name, score) in enumerate(top_scores):
            entry = board_font.render(f"#{idx+1} {name}: {score}", True, WHITE)
            self.screen.blit(entry, (self.width - 200, 10 + idx*25))
        
        # Start message
        if not self.started:
            msg_font = pygame.font.Font(None, 48)
            msg = msg_font.render("Press SPACE to Start", True, WHITE)
            msg_rect = msg.get_rect(center=(self.width // 2, self.height // 2))
            
            # Pulsing effect
            pulse = int(255 * (0.7 + 0.3 * math.sin(pygame.time.get_ticks() / 200)))
            msg = msg_font.render("Press SPACE to Start", True, (pulse, pulse, pulse))
            self.screen.blit(msg, msg_rect)
        
        # Game over
        if self.game_over:
            overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 200))
            self.screen.blit(overlay, (0, 0))
            
            go_font = pygame.font.Font(None, 90)
            go_text = go_font.render("GAME OVER", True, RED)
            rect = go_text.get_rect(center=(self.width//2, self.height//2 - 60))
            
            # Glow
            for offset in range(4, 0, -1):
                glow = go_font.render("GAME OVER", True, (255, 50, 50, 100))
                self.screen.blit(glow, (rect.x - offset, rect.y - offset))
            
            self.screen.blit(go_text, rect)
            
            final_font = pygame.font.Font(None, 48)
            final_text = final_font.render(f"Score: {self.score}", True, GLOW_YELLOW)
            final_rect = final_text.get_rect(center=(self.width//2, self.height//2 + 10))
            self.screen.blit(final_text, final_rect)
            
            inst_font = pygame.font.Font(None, 32)
            inst_text = inst_font.render("Press R to Restart or ESC for Menu", True, WHITE)
            inst_rect = inst_text.get_rect(center=(self.width//2, self.height//2 + 70))
            self.screen.blit(inst_text, inst_rect)


async def run_flappy(screen, player_id, player_name):
    game = FlappyGame(screen, player_id, player_name)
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
