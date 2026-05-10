"""
BREAKOUT GAME - ULTIMATE POWER-PACKED EDITION
- 15 Unique Themed Levels
- 15 Different Tile Styles
- 15 Brick Layouts
- 10 Power-ups
- Themed Backgrounds
- Boss Levels
- Laser Mode
- Full Feature Set
"""
import pygame
import asyncio
import random
import math
from utils.colors import *
from utils import db
from utils.sounds import play_sound

# 15 COMPLETE LEVEL THEMES
LEVEL_THEMES = {
    1: {'name': 'Classic Arcade', 'bg_colors': [(5, 5, 20), (15, 15, 35)], 'tile_style': 'classic',
        'brick_colors': [RED, ORANGE, YELLOW, GREEN, CYAN, PURPLE], 'paddle_color': ACCENT_BLUE, 'special_bricks': False},
    2: {'name': 'Neon City', 'bg_colors': [(10, 0, 20), (30, 0, 40)], 'tile_style': 'neon',
        'brick_colors': [NEON_PINK, NEON_PURPLE, CYAN, NEON_BLUE], 'paddle_color': NEON_PINK, 'special_bricks': True},
    3: {'name': 'Ocean Depths', 'bg_colors': [(0, 10, 30), (0, 30, 60)], 'tile_style': 'glossy',
        'brick_colors': [(0, 100, 150), (0, 150, 200), (100, 200, 255), (0, 200, 200)], 'paddle_color': CYAN, 'special_bricks': False},
    4: {'name': 'Fire Temple', 'bg_colors': [(30, 0, 0), (50, 10, 0)], 'tile_style': 'crystal',
        'brick_colors': [(200, 0, 0), (255, 50, 0), (255, 150, 0), GOLD], 'paddle_color': ACCENT_ORANGE, 'special_bricks': True},
    5: {'name': 'Space Station', 'bg_colors': [(5, 5, 15), (20, 20, 40)], 'tile_style': 'metallic',
        'brick_colors': [SILVER, (100, 100, 120), (150, 150, 170), WHITE], 'paddle_color': SILVER, 'special_bricks': True},
    6: {'name': 'Candy Land', 'bg_colors': [(40, 20, 40), (60, 40, 80)], 'tile_style': 'candy',
        'brick_colors': [(255, 100, 200), (255, 200, 100), (100, 255, 200), (200, 100, 255)], 'paddle_color': (255, 150, 200), 'special_bricks': False},
    7: {'name': 'Jungle Ruins', 'bg_colors': [(10, 20, 5), (20, 40, 15)], 'tile_style': 'stone',
        'brick_colors': [(100, 150, 50), (150, 200, 100), (80, 120, 40), (120, 160, 80)], 'paddle_color': (100, 150, 50), 'special_bricks': True},
    8: {'name': 'Ice Palace', 'bg_colors': [(10, 20, 30), (20, 40, 60)], 'tile_style': 'ice',
        'brick_colors': [(150, 200, 255), (200, 230, 255), (100, 180, 255), WHITE], 'paddle_color': (150, 200, 255), 'special_bricks': True},
    9: {'name': 'Desert Oasis', 'bg_colors': [(40, 30, 10), (60, 50, 20)], 'tile_style': 'sand',
        'brick_colors': [(200, 180, 100), (220, 200, 150), (180, 150, 80), GOLD], 'paddle_color': GOLD, 'special_bricks': False},
    10: {'name': 'Cyberpunk', 'bg_colors': [(20, 0, 20), (40, 0, 40)], 'tile_style': 'hologram',
         'brick_colors': [NEON_PINK, CYAN, NEON_PURPLE, NEON_GREEN], 'paddle_color': CYAN, 'special_bricks': True},
    11: {'name': 'Volcano Core', 'bg_colors': [(30, 5, 0), (50, 20, 0)], 'tile_style': 'lava',
         'brick_colors': [(150, 0, 0), (200, 50, 0), (255, 100, 0), (255, 200, 0)], 'paddle_color': (255, 100, 0), 'special_bricks': True},
    12: {'name': 'Galaxy Quest', 'bg_colors': [(0, 0, 15), (10, 10, 30)], 'tile_style': 'cosmic',
         'brick_colors': [(100, 0, 200), (150, 0, 255), (200, 100, 255), (255, 150, 255)], 'paddle_color': (200, 100, 255), 'special_bricks': True},
    13: {'name': 'Rainbow Dreams', 'bg_colors': [(20, 20, 40), (40, 40, 70)], 'tile_style': 'rainbow',
         'brick_colors': [RED, ORANGE, YELLOW, GREEN, CYAN, ACCENT_BLUE, PURPLE], 'paddle_color': (255, 150, 255), 'special_bricks': False},
    14: {'name': 'Shadow Realm', 'bg_colors': [(5, 5, 10), (15, 15, 25)], 'tile_style': 'shadow',
         'brick_colors': [(50, 0, 50), (80, 0, 80), (100, 0, 100), (150, 0, 150)], 'paddle_color': (100, 0, 100), 'special_bricks': True},
    15: {'name': 'Final Boss', 'bg_colors': [(20, 0, 0), (40, 10, 10)], 'tile_style': 'boss',
         'brick_colors': [(150, 0, 0), (200, 0, 0), (255, 50, 50), GOLD], 'paddle_color': GOLD, 'special_bricks': True}
}


class Brick:
    """Brick with 15 different visual styles"""
    def __init__(self, x, y, width, height, color, hits=1, style='classic'):
        self.rect = pygame.Rect(x, y, width, height)
        self.color = color
        self.hits = hits
        self.max_hits = hits
        self.style = style
        self.pulse = random.uniform(0, 6.28)
        
    def draw(self, screen):
        """Draw brick based on style"""
        self.pulse += 0.05
        
        if self.style == 'classic':
            pygame.draw.rect(screen, self.color, self.rect, border_radius=5)
            dark = tuple(max(0, c - 40) for c in self.color)
            pygame.draw.rect(screen, dark, self.rect, 2, border_radius=5)
            shine = pygame.Rect(self.rect.x + 3, self.rect.y + 3, self.rect.width - 6, 8)
            shine_surf = pygame.Surface((shine.width, shine.height), pygame.SRCALPHA)
            for i in range(shine.height):
                alpha = int(80 * (1 - i / shine.height))
                pygame.draw.line(shine_surf, (255, 255, 255, alpha), (0, i), (shine.width, i))
            screen.blit(shine_surf, shine)
            
        elif self.style == 'neon':
            for i in range(3, 0, -1):
                glow_rect = self.rect.inflate(i*2, i*2)
                glow_surf = pygame.Surface((glow_rect.width, glow_rect.height), pygame.SRCALPHA)
                pygame.draw.rect(glow_surf, (*self.color, 50), glow_surf.get_rect(), border_radius=5)
                screen.blit(glow_surf, glow_rect)
            pygame.draw.rect(screen, self.color, self.rect, border_radius=5)
            pygame.draw.rect(screen, WHITE, self.rect, 2, border_radius=5)
            
        elif self.style == 'glossy':
            pygame.draw.rect(screen, self.color, self.rect, border_radius=8)
            highlight = pygame.Surface((self.rect.width - 10, self.rect.height // 2), pygame.SRCALPHA)
            for i in range(highlight.get_height()):
                alpha = int(100 * (1 - i / highlight.get_height()))
                pygame.draw.line(highlight, (255, 255, 255, alpha), (0, i), (highlight.get_width(), i))
            screen.blit(highlight, (self.rect.x + 5, self.rect.y + 3))
            pygame.draw.rect(screen, WHITE, self.rect, 2, border_radius=8)
            
        elif self.style == 'crystal':
            points = [(self.rect.centerx, self.rect.top), (self.rect.right - 5, self.rect.centery),
                     (self.rect.centerx, self.rect.bottom), (self.rect.left + 5, self.rect.centery)]
            pygame.draw.polygon(screen, self.color, points)
            pygame.draw.polygon(screen, WHITE, points, 2)
            for i in range(3):
                inner_points = [(p[0] + (self.rect.centerx - p[0]) * 0.3 * i, p[1] + (self.rect.centery - p[1]) * 0.3 * i) for p in points]
                pygame.draw.polygon(screen, (255, 255, 255, 50), inner_points, 1)
            
        elif self.style == 'metallic':
            pygame.draw.rect(screen, self.color, self.rect, border_radius=3)
            for i in range(0, self.rect.height, 3):
                alpha = 30 if i % 6 == 0 else 15
                line_surf = pygame.Surface((self.rect.width, 1), pygame.SRCALPHA)
                line_surf.fill((255, 255, 255, alpha))
                screen.blit(line_surf, (self.rect.x, self.rect.y + i))
            pygame.draw.rect(screen, (200, 200, 200), self.rect, 2, border_radius=3)
            
        elif self.style == 'candy':
            pygame.draw.rect(screen, self.color, self.rect, border_radius=12)
            pygame.draw.circle(screen, (255, 255, 255, 120), (self.rect.x + 12, self.rect.y + 10), 7)
            pygame.draw.circle(screen, (255, 255, 255, 80), (self.rect.right - 15, self.rect.bottom - 12), 5)
            dark = tuple(max(0, int(c * 0.7)) for c in self.color)
            pygame.draw.rect(screen, dark, self.rect, 3, border_radius=12)
            
        elif self.style == 'stone':
            pygame.draw.rect(screen, self.color, self.rect, border_radius=2)
            for _ in range(8):
                x = self.rect.x + random.randint(2, self.rect.width - 2)
                y = self.rect.y + random.randint(2, self.rect.height - 2)
                size = random.randint(2, 4)
                crack_surf = pygame.Surface((size, size), pygame.SRCALPHA)
                crack_surf.fill((0, 0, 0, 40))
                screen.blit(crack_surf, (x, y))
            dark = tuple(max(0, int(c * 0.6)) for c in self.color)
            pygame.draw.rect(screen, dark, self.rect, 2, border_radius=2)
            
        elif self.style == 'ice':
            ice_surf = pygame.Surface((self.rect.width, self.rect.height), pygame.SRCALPHA)
            pygame.draw.rect(ice_surf, (*self.color, 200), ice_surf.get_rect(), border_radius=6)
            screen.blit(ice_surf, self.rect)
            pygame.draw.rect(screen, WHITE, self.rect, 2, border_radius=6)
            pygame.draw.line(screen, (255, 255, 255, 150), (self.rect.x + 5, self.rect.y + 5), (self.rect.x + 15, self.rect.y + 15), 2)
            pygame.draw.line(screen, (255, 255, 255, 150), (self.rect.right - 15, self.rect.y + 5), (self.rect.right - 5, self.rect.y + 15), 2)
                           
        elif self.style == 'sand':
            pygame.draw.rect(screen, self.color, self.rect, border_radius=4)
            for _ in range(15):
                x = self.rect.x + random.randint(0, self.rect.width)
                y = self.rect.y + random.randint(0, self.rect.height)
                dot_surf = pygame.Surface((2, 2), pygame.SRCALPHA)
                dot_surf.fill((200, 180, 100, 60))
                screen.blit(dot_surf, (x, y))
                
        elif self.style == 'hologram':
            pulse_alpha = int(100 + 100 * math.sin(self.pulse))
            holo_surf = pygame.Surface((self.rect.width, self.rect.height), pygame.SRCALPHA)
            pygame.draw.rect(holo_surf, (*self.color, pulse_alpha), holo_surf.get_rect(), border_radius=5)
            screen.blit(holo_surf, self.rect)
            pygame.draw.rect(screen, self.color, self.rect, 2, border_radius=5)
            for i in range(0, self.rect.height, 4):
                line_alpha = int(50 + 50 * math.sin(self.pulse + i * 0.5))
                line_surf = pygame.Surface((self.rect.width, 1), pygame.SRCALPHA)
                line_surf.fill((255, 255, 255, line_alpha))
                screen.blit(line_surf, (self.rect.x, self.rect.y + i))
            
        elif self.style == 'lava':
            pulse_color = tuple(min(255, int(c + 50 * math.sin(self.pulse))) for c in self.color)
            pygame.draw.rect(screen, pulse_color, self.rect, border_radius=5)
            bubble_y = int(self.rect.centery + 5 * math.sin(self.pulse * 2))
            pygame.draw.circle(screen, (255, 200, 0, 150), (self.rect.centerx, bubble_y), 4)
            pygame.draw.rect(screen, (255, 200, 0), self.rect, 2, border_radius=5)
            
        elif self.style == 'cosmic':
            pygame.draw.rect(screen, self.color, self.rect, border_radius=7)
            for _ in range(5):
                x = self.rect.x + random.randint(5, self.rect.width - 5)
                y = self.rect.y + random.randint(5, self.rect.height - 5)
                star_size = random.randint(1, 3)
                pygame.draw.circle(screen, (255, 255, 255, 150), (x, y), star_size)
            pygame.draw.rect(screen, (200, 150, 255), self.rect, 2, border_radius=7)
                
        elif self.style == 'rainbow':
            for i in range(self.rect.height):
                blend = i / self.rect.height
                hue_shift = (self.pulse + blend) % 1.0
                r = int(abs(math.sin(hue_shift * math.pi * 2)) * 255)
                g = int(abs(math.sin((hue_shift + 0.33) * math.pi * 2)) * 255)
                b = int(abs(math.sin((hue_shift + 0.66) * math.pi * 2)) * 255)
                pygame.draw.line(screen, (r, g, b), (self.rect.x, self.rect.y + i), (self.rect.right, self.rect.y + i))
            pygame.draw.rect(screen, WHITE, self.rect, 2, border_radius=5)
            
        elif self.style == 'shadow':
            shadow_surf = pygame.Surface((self.rect.width, self.rect.height), pygame.SRCALPHA)
            pygame.draw.rect(shadow_surf, (*self.color, 180), shadow_surf.get_rect(), border_radius=5)
            screen.blit(shadow_surf, self.rect)
            pulse_border = tuple(min(255, int(c + 100 * math.sin(self.pulse))) for c in self.color)
            pygame.draw.rect(screen, pulse_border, self.rect, 2, border_radius=5)
            
        elif self.style == 'boss':
            pygame.draw.rect(screen, self.color, self.rect, border_radius=4)
            plate_w = self.rect.width // 3
            for i in range(3):
                plate_rect = pygame.Rect(self.rect.x + i * plate_w + 1, self.rect.y + 2, plate_w - 2, self.rect.height - 4)
                dark = tuple(max(0, int(c * 0.6)) for c in self.color)
                pygame.draw.rect(screen, dark, plate_rect, 1)
            pygame.draw.rect(screen, GOLD, self.rect, 3, border_radius=4)
            rivet_y = [self.rect.y + 5, self.rect.bottom - 5]
            for y in rivet_y:
                for x in [self.rect.x + 10, self.rect.centerx, self.rect.right - 10]:
                    pygame.draw.circle(screen, (100, 100, 100), (x, y), 2)
        
        if self.max_hits > 1:
            font = pygame.font.Font(None, 18)
            text = font.render(str(self.hits), True, WHITE if self.hits > 1 else RED)
            text_rect = text.get_rect(center=self.rect.center)
            pygame.draw.circle(screen, BLACK, text_rect.center, 12)
            pygame.draw.circle(screen, GOLD if self.hits == self.max_hits else WHITE, text_rect.center, 12, 2)
            screen.blit(text, text_rect)


class PowerUp:
    """10 different power-ups"""
    def __init__(self, x, y, power_type):
        self.x = x
        self.y = y
        self.size = 24
        self.power_type = power_type
        self.vy = 3
        self.active = True
        self.pulse = 0
        
        self.powers = {
            'expand': {'color': ACCENT_BLUE, 'symbol': '⬌'},
            'shrink': {'color': ACCENT_RED, 'symbol': '⬍'},
            'multi': {'color': ACCENT_ORANGE, 'symbol': '●'},
            'laser': {'color': (255, 0, 100), 'symbol': '⚡'},
            'life': {'color': ACCENT_GREEN, 'symbol': '♥'},
            'speed_up': {'color': ACCENT_PURPLE, 'symbol': '↑'},
            'speed_down': {'color': ACCENT_TEAL, 'symbol': '↓'},
            'sticky': {'color': GOLD, 'symbol': '⊙'},
            'fireball': {'color': (255, 100, 0), 'symbol': '●'},
            'shield': {'color': (100, 200, 255), 'symbol': '◉'},
        }
        
    def update(self):
        self.y += self.vy
        self.pulse += 0.1
        
    def draw(self, screen):
        power = self.powers[self.power_type]
        pulse_size = 2 + int(2 * math.sin(self.pulse))
        
        for i in range(3, 0, -1):
            glow_size = self.size + i*6 + pulse_size
            glow_surf = pygame.Surface((glow_size, glow_size), pygame.SRCALPHA)
            center = glow_size // 2
            pygame.draw.circle(glow_surf, (*power['color'], 40), (center, center), center)
            screen.blit(glow_surf, (self.x - i*3 - pulse_size//2, self.y - i*3 - pulse_size//2))
        
        pygame.draw.circle(screen, power['color'], (int(self.x + self.size//2), int(self.y + self.size//2)), self.size//2)
        pygame.draw.circle(screen, WHITE, (int(self.x + self.size//2), int(self.y + self.size//2)), self.size//2, 2)
        
        font = pygame.font.Font(None, 22)
        text = font.render(power['symbol'], True, WHITE)
        text_rect = text.get_rect(center=(self.x + self.size//2, self.y + self.size//2))
        screen.blit(text, text_rect)


class Laser:
    """Laser projectile"""
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 5
        self.height = 20
        self.speed = 12
        self.active = True
        
    def update(self):
        self.y -= self.speed
        if self.y < 0:
            self.active = False
            
    def draw(self, screen):
        pygame.draw.rect(screen, ACCENT_RED, (self.x, self.y, self.width, self.height))
        pygame.draw.rect(screen, (255, 150, 0), (self.x, self.y, self.width, self.height//3))
        pygame.draw.rect(screen, WHITE, (self.x + 1, self.y + 2, self.width - 2, 4))


class BreakoutGame:
    """ULTIMATE Breakout Game"""
    
    def __init__(self, screen, player_id, player_name):
        self.screen = screen
        self.width = screen.get_width()
        self.height = screen.get_height()
        self.player_id = player_id
        self.player_name = player_name
        self.level = 1
        self.stars = [(random.randint(0, self.width), random.randint(0, self.height), random.randint(1, 3)) for _ in range(100)]
        self.reset_game()
        
    def reset_game(self):
        self.paddle_width = 120
        self.paddle_height = 20
        self.paddle_x = self.width // 2 - self.paddle_width // 2
        self.paddle_y = self.height - 50
        self.paddle_speed = 10
        
        self.balls = []
        self.add_ball(self.width // 2, self.paddle_y - 30, 5, -5)
        
        self.bricks = []
        self.powerups = []
        self.lasers = []
        self.particles = []
        
        self.score = 0
        self.lives = 3
        self.game_over = False
        self.victory = False
        
        self.paddle_expanded = False
        self.expand_timer = 0
        self.laser_mode = False
        self.laser_timer = 0
        self.ball_speed_multiplier = 1.0
        self.sticky_paddle = False
        self.sticky_timer = 0
        self.fireball_mode = False
        self.fireball_timer = 0
        self.shield_active = False
        self.shield_timer = 0
        
        self.current_theme = self.get_theme()
        self.generate_level()
        
    def get_theme(self):
        theme_num = ((self.level - 1) % 15) + 1
        return LEVEL_THEMES[theme_num]

    def add_ball(self, x, y, dx, dy):
        self.balls.append({'x': x, 'y': y, 'dx': dx, 'dy': dy, 'size': 10, 'active': True, 'stuck': False})

    def generate_level(self):
        self.bricks = []
        bw, bh, pad = 70, 25, 5
        theme = self.current_theme
        layout = ((self.level - 1) % 15) + 1
        
        if layout == 1:  # Rows
            for row in range(6):
                for col in range(12):
                    x, y = 50 + col * (bw + pad), 100 + row * (bh + pad)
                    color = theme['brick_colors'][row % len(theme['brick_colors'])]
                    hits = 2 if theme['special_bricks'] and random.random() < 0.3 else 1
                    self.bricks.append(Brick(x, y, bw, bh, color, hits, theme['tile_style']))
                    
        elif layout == 2:  # Pyramid
            for row in range(8):
                count = 12 - row
                start_x = 50 + (row * (bw + pad) // 2)
                for col in range(count):
                    x, y = start_x + col * (bw + pad), 100 + row * (bh + pad)
                    color = theme['brick_colors'][row % len(theme['brick_colors'])]
                    hits = 2 if theme['special_bricks'] and row < 3 else 1
                    self.bricks.append(Brick(x, y, bw, bh, color, hits, theme['tile_style']))
                    
        elif layout == 3:  # Diamond
            for row in range(8):
                count = row * 2 + 2 if row < 4 else (8 - row) * 2
                start_x = self.width // 2 - (count * (bw + pad)) // 2
                for col in range(count):
                    x, y = start_x + col * (bw + pad), 100 + row * (bh + pad)
                    color = random.choice(theme['brick_colors'])
                    self.bricks.append(Brick(x, y, bw, bh, color, 1, theme['tile_style']))
                    
        elif layout == 4:  # Circles
            cx, cy = self.width // 2, 250
            for r_mult in range(1, 5):
                radius, count = r_mult * 60, r_mult * 8
                for i in range(count):
                    angle = (i / count) * 2 * math.pi
                    x = cx + radius * math.cos(angle) - bw // 2
                    y = cy + radius * math.sin(angle) - bh // 2
                    color = theme['brick_colors'][(r_mult - 1) % len(theme['brick_colors'])]
                    self.bricks.append(Brick(int(x), int(y), bw, bh, color, 1, theme['tile_style']))
                    
        elif layout == 5:  # Checkerboard
            for row in range(8):
                for col in range(12):
                    if (row + col) % 2 == 0:
                        x, y = 50 + col * (bw + pad), 100 + row * (bh + pad)
                        color = theme['brick_colors'][0 if row % 2 == 0 else 1]
                        self.bricks.append(Brick(x, y, bw, bh, color, 1, theme['tile_style']))
                        
        elif layout == 6:  # Fortress
            for row in range(8):
                for col in [0, 1, 10, 11]:
                    x, y = 50 + col * (bw + pad), 100 + row * (bh + pad)
                    self.bricks.append(Brick(x, y, bw, bh, DARK_GRAY, 2, theme['tile_style']))
            for row in range(3, 6):
                for col in range(4, 8):
                    x, y = 50 + col * (bw + pad), 100 + row * (bh + pad)
                    self.bricks.append(Brick(x, y, bw, bh, GOLD, 1, theme['tile_style']))
                    
        elif layout == 7:  # X Pattern
            for row in range(8):
                for col in range(12):
                    if col == row or col == 11 - row:
                        x, y = 50 + col * (bw + pad), 100 + row * (bh + pad)
                        color = theme['brick_colors'][0 if col == row else 1]
                        self.bricks.append(Brick(x, y, bw, bh, color, 1, theme['tile_style']))
                        
        elif layout == 8:  # Target rings
            cx, cy = self.width // 2, 250
            for r_mult in range(4, 0, -1):
                count, radius = r_mult * 10, r_mult * 50
                for i in range(count):
                    angle = (i / count) * 2 * math.pi
                    x = cx + radius * math.cos(angle) - bw // 2
                    y = cy + radius * math.sin(angle) - bh // 2
                    color = theme['brick_colors'][(4 - r_mult) % len(theme['brick_colors'])]
                    hits = 1 if r_mult > 2 else 2
                    self.bricks.append(Brick(int(x), int(y), bw, bh, color, hits, theme['tile_style']))
                    
        elif layout == 9:  # Heart
            for angle in range(0, 360, 10):
                t = math.radians(angle)
                x = 16 * math.sin(t) ** 3
                y = -(13 * math.cos(t) - 5 * math.cos(2*t) - 2 * math.cos(3*t) - math.cos(4*t))
                px, py = x * 15 + self.width // 2, y * 15 + 250
                color = random.choice(theme['brick_colors'])
                self.bricks.append(Brick(int(px) - bw // 2, int(py) - bh // 2, bw, bh, color, 1, theme['tile_style']))
                
        elif layout == 10:  # Rainbow Arch
            for row in range(7):
                count = 10 - row // 2
                start_x = 50 + (row * 30)
                for col in range(count):
                    x, y = start_x + col * (bw + pad), 100 + row * (bh + pad)
                    color = theme['brick_colors'][row % len(theme['brick_colors'])]
                    self.bricks.append(Brick(x, y, bw, bh, color, 1, theme['tile_style']))
                    
        elif layout == 11:  # Maze
            pattern = [[1]*12, [1,0,0,0,1,0,0,0,0,1,0,1], [1,0,1,0,1,0,1,1,0,1,0,1], 
                      [1,0,1,0,0,0,1,0,0,0,0,1], [1,0,1,1,1,0,1,0,1,1,1,1], 
                      [1,0,0,0,0,0,0,0,0,0,0,1], [1]*12]
            for row, p_row in enumerate(pattern):
                for col, has in enumerate(p_row):
                    if has:
                        x, y = 50 + col * (bw + pad), 100 + row * (bh + pad)
                        color = theme['brick_colors'][0]
                        self.bricks.append(Brick(x, y, bw, bh, color, 1, theme['tile_style']))
                        
        elif layout == 12:  # Spiral
            angle, radius = 0, 30
            while radius < 200:
                x = self.width // 2 + radius * math.cos(angle) - bw // 2
                y = 250 + radius * math.sin(angle) - bh // 2
                color = theme['brick_colors'][int(radius / 40) % len(theme['brick_colors'])]
                self.bricks.append(Brick(int(x), int(y), bw, bh, color, 1, theme['tile_style']))
                angle += 0.3
                radius += 3
                
        elif layout == 13:  # Grid with gaps
            for row in range(8):
                for col in range(12):
                    if (row % 2 == 0 and col % 2 == 0) or (row % 2 == 1 and col % 2 == 1):
                        x, y = 50 + col * (bw + pad), 100 + row * (bh + pad)
                        color = theme['brick_colors'][0 if row % 2 == 0 else 1]
                        self.bricks.append(Brick(x, y, bw, bh, color, 1, theme['tile_style']))
                        
        elif layout == 14:  # Star
            for i in range(10):
                angle = (i * 36 - 90) * math.pi / 180
                radius = 120 if i % 2 == 0 else 60
                x = self.width // 2 + radius * math.cos(angle) - bw // 2
                y = 250 + radius * math.sin(angle) - bh // 2
                color = theme['brick_colors'][i % len(theme['brick_colors'])]
                self.bricks.append(Brick(int(x), int(y), bw, bh, color, 1, theme['tile_style']))
                
        elif layout == 15:  # Boss
            for row in range(3):
                for col in range(12):
                    x, y = 50 + col * (bw + pad), 100 + row * (bh + pad)
                    self.bricks.append(Brick(x, y, bw, bh, RED, 3, theme['tile_style']))
            for row in range(3, 6):
                for col in range(12):
                    x, y = 50 + col * (bw + pad), 100 + row * (bh + pad)
                    self.bricks.append(Brick(x, y, bw, bh, ORANGE, 2, theme['tile_style']))
            for row in range(6, 8):
                for col in range(12):
                    if (row + col) % 3 == 0:
                        x, y = 50 + col * (bw + pad), 100 + row * (bh + pad)
                        self.bricks.append(Brick(x, y, bw, bh, YELLOW, 1, theme['tile_style']))
                        
    def spawn_powerup(self, x, y):
        if random.random() < 0.3:
            types = ['expand', 'shrink', 'multi', 'laser', 'life', 'speed_up', 'speed_down', 'sticky', 'fireball', 'shield']
            self.powerups.append(PowerUp(x, y, random.choice(types)))
            
    def handle_input(self, keys):
        if keys[pygame.K_LEFT] and self.paddle_x > 0:
            self.paddle_x -= self.paddle_speed
        if keys[pygame.K_RIGHT] and self.paddle_x < self.width - self.paddle_width:
            self.paddle_x += self.paddle_speed
        if keys[pygame.K_SPACE] and self.laser_mode and len(self.lasers) < 5:
            self.lasers.append(Laser(self.paddle_x + 20, self.paddle_y))
            self.lasers.append(Laser(self.paddle_x + self.paddle_width - 25, self.paddle_y))
            play_sound('menu_select')
            
    def update(self):
        if self.game_over or self.victory:
            for p in self.particles[:]:
                p['x'] += p['vx']
                p['y'] += p['vy']
                p['life'] -= 1
                if p['life'] <= 0:
                    self.particles.remove(p)
            return
        
        if self.expand_timer > 0:
            self.expand_timer -= 1
            if self.expand_timer == 0:
                self.paddle_expanded = False
                self.paddle_width = 120
        if self.laser_timer > 0:
            self.laser_timer -= 1
            if self.laser_timer == 0:
                self.laser_mode = False
        if self.sticky_timer > 0:
            self.sticky_timer -= 1
            if self.sticky_timer == 0:
                self.sticky_paddle = False
        if self.fireball_timer > 0:
            self.fireball_timer -= 1
            if self.fireball_timer == 0:
                self.fireball_mode = False
        if self.shield_timer > 0:
            self.shield_timer -= 1
            if self.shield_timer == 0:
                self.shield_active = False
        
        for ball in self.balls[:]:
            if not ball['active']:
                continue
            if ball['stuck']:
                ball['x'] = self.paddle_x + self.paddle_width // 2
                ball['y'] = self.paddle_y - 15
                continue
                
            ball['x'] += ball['dx'] * self.ball_speed_multiplier
            ball['y'] += ball['dy'] * self.ball_speed_multiplier
            
            if ball['x'] <= 0 or ball['x'] >= self.width - ball['size']:
                ball['dx'] *= -1
                play_sound('menu_hover')
            if ball['y'] <= 0:
                ball['dy'] *= -1
                play_sound('menu_hover')
                
            paddle_rect = pygame.Rect(self.paddle_x, self.paddle_y, self.paddle_width, self.paddle_height)
            ball_rect = pygame.Rect(ball['x'], ball['y'], ball['size'], ball['size'])
            if paddle_rect.colliderect(ball_rect) and ball['dy'] > 0:
                if self.sticky_paddle:
                    ball['stuck'] = True
                else:
                    ball['dy'] = -abs(ball['dy'])
                    offset = (ball['x'] - (self.paddle_x + self.paddle_width / 2)) / (self.paddle_width / 2)
                    ball['dx'] = offset * 6
                play_sound('score')
                self.create_particles(ball['x'], ball['y'], self.current_theme['paddle_color'], 5)
                
            for brick in self.bricks[:]:
                if brick.rect.colliderect(ball_rect):
                    if not self.fireball_mode:
                        brick.hits -= 1
                    else:
                        brick.hits = 0
                        
                    if brick.hits <= 0:
                        self.bricks.remove(brick)
                        self.score += 10
                        self.spawn_powerup(brick.rect.centerx, brick.rect.centery)
                        play_sound('score')
                        self.create_particles(brick.rect.centerx, brick.rect.centery, brick.color, 10)
                    
                    if not self.fireball_mode:
                        if abs(ball['x'] - brick.rect.left) < 5 or abs(ball['x'] - brick.rect.right) < 5:
                            ball['dx'] *= -1
                        else:
                            ball['dy'] *= -1
                    break
                    
            if ball['y'] > self.height:
                ball['active'] = False
                
        self.balls = [b for b in self.balls if b['active']]
        
        if len(self.balls) == 0:
            if self.shield_active:
                self.shield_active = False
                self.shield_timer = 0
                self.add_ball(self.width // 2, self.paddle_y - 30, 5, -5)
                play_sound('powerup')
            else:
                self.lives -= 1
                if self.lives <= 0:
                    self.game_over = True
                    db.save_score(self.player_id, "breakout", self.score)
                    self.create_particles(self.width // 2, self.height // 2, RED, 30)
                    play_sound('game_over')
                else:
                    self.add_ball(self.width // 2, self.paddle_y - 30, 5, -5)
                    play_sound('game_over')
                    
        for powerup in self.powerups[:]:
            powerup.update()
            powerup_rect = pygame.Rect(powerup.x, powerup.y, powerup.size, powerup.size)
            paddle_rect = pygame.Rect(self.paddle_x, self.paddle_y, self.paddle_width, self.paddle_height)
            if paddle_rect.colliderect(powerup_rect):
                self.activate_powerup(powerup.power_type)
                self.powerups.remove(powerup)
                play_sound('powerup')
            elif powerup.y > self.height:
                self.powerups.remove(powerup)
                
        for laser in self.lasers[:]:
            laser.update()
            if not laser.active:
                self.lasers.remove(laser)
                continue
            laser_rect = pygame.Rect(laser.x, laser.y, laser.width, laser.height)
            for brick in self.bricks[:]:
                if brick.rect.colliderect(laser_rect):
                    brick.hits -= 1
                    if brick.hits <= 0:
                        self.bricks.remove(brick)
                        self.score += 10
                        self.create_particles(brick.rect.centerx, brick.rect.centery, brick.color, 10)
                        play_sound('score')
                    laser.active = False
                    break
                    
        if len(self.bricks) == 0:
            self.victory = True
            self.score += 100 * self.level
            db.save_score(self.player_id, "breakout", self.score)
            self.create_particles(self.width // 2, self.height // 2, GOLD, 50)
            play_sound('powerup')
            
        for p in self.particles[:]:
            p['x'] += p['vx']
            p['y'] += p['vy']
            p['life'] -= 1
            if p['life'] <= 0:
                self.particles.remove(p)
                
    def activate_powerup(self, power_type):
        if power_type == 'expand':
            self.paddle_expanded = True
            self.paddle_width = 180
            self.expand_timer = 300
        elif power_type == 'shrink':
            self.paddle_width = 80
            self.expand_timer = 300
        elif power_type == 'multi':
            if self.balls:
                ball = self.balls[0]
                self.add_ball(ball['x'], ball['y'], ball['dx'] + 2, ball['dy'])
                self.add_ball(ball['x'], ball['y'], ball['dx'] - 2, ball['dy'])
        elif power_type == 'laser':
            self.laser_mode = True
            self.laser_timer = 300
        elif power_type == 'life':
            self.lives += 1
        elif power_type == 'speed_up':
            self.ball_speed_multiplier = min(2.0, self.ball_speed_multiplier + 0.3)
        elif power_type == 'speed_down':
            self.ball_speed_multiplier = max(0.5, self.ball_speed_multiplier - 0.3)
        elif power_type == 'sticky':
            self.sticky_paddle = True
            self.sticky_timer = 200
        elif power_type == 'fireball':
            self.fireball_mode = True
            self.fireball_timer = 200
        elif power_type == 'shield':
            self.shield_active = True
            self.shield_timer = 300
            
    def create_particles(self, x, y, color, count):
        for _ in range(count):
            self.particles.append({
                'x': x, 'y': y, 'vx': random.uniform(-5, 5), 'vy': random.uniform(-5, 5),
                'color': color, 'life': 30
            })
            
    def draw_background(self):
        theme = self.current_theme
        for y in range(self.height):
            blend = y / self.height
            r = int(theme['bg_colors'][0][0] * (1 - blend) + theme['bg_colors'][1][0] * blend)
            g = int(theme['bg_colors'][0][1] * (1 - blend) + theme['bg_colors'][1][1] * blend)
            b = int(theme['bg_colors'][0][2] * (1 - blend) + theme['bg_colors'][1][2] * blend)
            pygame.draw.line(self.screen, (r, g, b), (0, y), (self.width, y))
        
        for sx, sy, size in self.stars:
            alpha = int(100 + 100 * math.sin((sx + sy) * 0.1))
            star_surf = pygame.Surface((size*2, size*2), pygame.SRCALPHA)
            pygame.draw.circle(star_surf, (255, 255, 255, alpha), (size, size), size)
            self.screen.blit(star_surf, (sx, sy))
            
    def draw(self):
        self.draw_background()
        
        for p in self.particles:
            size = max(1, int(4 * (p['life'] / 30)))
            pygame.draw.circle(self.screen, p['color'], (int(p['x']), int(p['y'])), size)
            
        for brick in self.bricks:
            brick.draw(self.screen)
            
        paddle_rect = pygame.Rect(self.paddle_x, self.paddle_y, self.paddle_width, self.paddle_height)
        
        if self.laser_mode:
            glow = pygame.Surface((self.paddle_width + 20, self.paddle_height + 20), pygame.SRCALPHA)
            pygame.draw.rect(glow, (255, 0, 0, 100), (10, 10, self.paddle_width, self.paddle_height), border_radius=10)
            self.screen.blit(glow, (self.paddle_x - 10, self.paddle_y - 10))
        
        if self.shield_active:
            shield_surf = pygame.Surface((self.paddle_width + 40, 60), pygame.SRCALPHA)
            pygame.draw.ellipse(shield_surf, (100, 200, 255, 80), shield_surf.get_rect())
            self.screen.blit(shield_surf, (self.paddle_x - 20, self.paddle_y - 20))
        
        paddle_color = self.current_theme['paddle_color']
        for i in range(self.paddle_height):
            blend = i / self.paddle_height
            r = int(paddle_color[0] * (1 - blend * 0.5))
            g = int(paddle_color[1] * (1 - blend * 0.5))
            b = int(paddle_color[2] * (1 - blend * 0.5))
            color = (max(0, min(255, r)), max(0, min(255, g)), max(0, min(255, b)))
            pygame.draw.line(self.screen, color, (self.paddle_x, self.paddle_y + i), (self.paddle_x + self.paddle_width, self.paddle_y + i))
        pygame.draw.rect(self.screen, CYAN, paddle_rect, 3, border_radius=8)
        
        for ball in self.balls:
            if ball['active']:
                ball_color = (255, 150, 0) if self.fireball_mode else WHITE
                glow_color = (255, 100, 0, 100) if self.fireball_mode else (255, 255, 255, 100)
                if self.fireball_mode:
                    for i in range(3, 0, -1):
                        glow_surf = pygame.Surface((ball['size']*2 + i*4, ball['size']*2 + i*4), pygame.SRCALPHA)
                        center = ball['size'] + i*2
                        pygame.draw.circle(glow_surf, glow_color, (center, center), ball['size'] + i*2)
                        self.screen.blit(glow_surf, (int(ball['x']) - i*2, int(ball['y']) - i*2))
                pygame.draw.circle(self.screen, ball_color, (int(ball['x']), int(ball['y'])), ball['size'])
                pygame.draw.circle(self.screen, CYAN, (int(ball['x']), int(ball['y'])), ball['size'], 2)
                
        for powerup in self.powerups:
            powerup.draw(self.screen)
            
        for laser in self.lasers:
            laser.draw(self.screen)
            
        hud_surf = pygame.Surface((self.width, 45), pygame.SRCALPHA)
        hud_surf.fill((0, 0, 0, 180))
        self.screen.blit(hud_surf, (0, 0))
        
        font = pygame.font.Font(None, 26)
        theme_text = font.render(f"Level {self.level}: {self.current_theme['name']}", True, GOLD)
        score_text = font.render(f"Score: {self.score}", True, WHITE)
        lives_text = font.render(f"Lives: {'♥' * self.lives}", True, RED)
        
        self.screen.blit(theme_text, (20, 12))
        self.screen.blit(score_text, (320, 12))
        self.screen.blit(lives_text, (self.width - 150, 12))
        
        y_offset = 55
        if self.expand_timer > 0:
            text = font.render(f"Expand: {self.expand_timer // 30}s", True, ACCENT_BLUE)
            self.screen.blit(text, (20, y_offset))
            y_offset += 25
        if self.laser_timer > 0:
            text = font.render(f"Laser: {self.laser_timer // 30}s", True, ACCENT_RED)
            self.screen.blit(text, (20, y_offset))
            y_offset += 25
        if self.sticky_timer > 0:
            text = font.render(f"Sticky: {self.sticky_timer // 30}s", True, GOLD)
            self.screen.blit(text, (20, y_offset))
            y_offset += 25
        if self.fireball_timer > 0:
            text = font.render(f"Fireball: {self.fireball_timer // 30}s", True, (255, 100, 0))
            self.screen.blit(text, (20, y_offset))
            y_offset += 25
        if self.shield_timer > 0:
            text = font.render(f"Shield: {self.shield_timer // 30}s", True, (100, 200, 255))
            self.screen.blit(text, (20, y_offset))
            
        if self.game_over or self.victory:
            overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 180))
            self.screen.blit(overlay, (0, 0))
            
            title_font = pygame.font.Font(None, 90)
            title = title_font.render("VICTORY!" if self.victory else "GAME OVER", True, GOLD if self.victory else RED)
            title_rect = title.get_rect(center=(self.width // 2, self.height // 2 - 50))
            self.screen.blit(title, title_rect)
            
            score_font = pygame.font.Font(None, 48)
            final = score_font.render(f"Final Score: {self.score}", True, WHITE)
            score_rect = final.get_rect(center=(self.width // 2, self.height // 2 + 20))
            self.screen.blit(final, score_rect)
            
            restart_font = pygame.font.Font(None, 32)
            restart = restart_font.render("Press R to Continue or ESC for Menu", True, TEXT_SECONDARY)
            restart_rect = restart.get_rect(center=(self.width // 2, self.height // 2 + 80))
            self.screen.blit(restart, restart_rect)


async def run_breakout(screen, player_id, player_name):
    """Run the ultimate breakout game"""
    game = BreakoutGame(screen, player_id, player_name)
    clock = pygame.time.Clock()
    running = True
    
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return "menu"
                elif event.key == pygame.K_r and (game.game_over or game.victory):
                    if game.victory:
                        game.level += 1
                    game.reset_game()
                elif event.key == pygame.K_SPACE and game.sticky_paddle:
                    for ball in game.balls:
                        if ball['stuck']:
                            ball['stuck'] = False
                    
        keys = pygame.key.get_pressed()
        game.handle_input(keys)
        game.update()
        game.draw()
        
        pygame.display.flip()
        clock.tick(60)
        await asyncio.sleep(0)
