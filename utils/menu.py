"""iOS-style Glassmorphism Menu - Premium & Classy"""
import pygame
import math
import random
from utils.colors import *


def draw_game_icon(surface, game_type, size=40):
    """Minimalist iOS-style icons"""
    icon_surf = pygame.Surface((size, size), pygame.SRCALPHA)
    center = size // 2
    
    if game_type == "snake":
        pygame.draw.circle(icon_surf, (52, 199, 89), (center-6, center), 6)
        pygame.draw.circle(icon_surf, (52, 199, 89), (center+2, center), 6)
        pygame.draw.circle(icon_surf, (52, 199, 89), (center+10, center), 6)
        pygame.draw.circle(icon_surf, WHITE, (center+12, center-2), 2)
    elif game_type == "pong":
        pygame.draw.rect(icon_surf, (0, 122, 255), (8, center-10, 4, 20), border_radius=2)
        pygame.draw.rect(icon_surf, (0, 122, 255), (size-12, center-10, 4, 20), border_radius=2)
        pygame.draw.circle(icon_surf, WHITE, (center, center), 4)
    elif game_type == "space_shooter":
        points = [(center, 8), (center-8, size-8), (center, size-12), (center+8, size-8)]
        pygame.draw.polygon(icon_surf, (10, 132, 255), points)
        pygame.draw.circle(icon_surf, (255, 159, 10), (center, size-10), 3)
    elif game_type == "breakout":
        colors = [(255, 59, 48), (255, 149, 0), (255, 204, 0)]
        for i in range(3):
            for j in range(4):
                pygame.draw.rect(icon_surf, colors[i], (6+j*7, 8+i*6, 6, 5), border_radius=1)
        pygame.draw.rect(icon_surf, (0, 122, 255), (center-10, size-10, 20, 4), border_radius=2)
    elif game_type == "tetris":
        pygame.draw.rect(icon_surf, (175, 82, 222), (10, 10, 8, 8), border_radius=1)
        pygame.draw.rect(icon_surf, (255, 204, 0), (19, 10, 8, 8), border_radius=1)
        pygame.draw.rect(icon_surf, (0, 122, 255), (10, 19, 8, 8), border_radius=1)
        pygame.draw.rect(icon_surf, (52, 199, 89), (19, 19, 8, 8), border_radius=1)
    elif game_type == "flappy":
        pygame.draw.circle(icon_surf, (255, 204, 0), (center, center), 9)
        pygame.draw.circle(icon_surf, WHITE, (center+3, center-2), 3)
        pygame.draw.circle(icon_surf, BLACK, (center+3, center-2), 1)
    elif game_type == "analytics":
        # Bar chart icon for analytics
        pygame.draw.rect(icon_surf, (0, 122, 255), (8, 22, 6, 13))
        pygame.draw.rect(icon_surf, (52, 199, 89), (16, 17, 6, 18))
        pygame.draw.rect(icon_surf, (255, 159, 10), (24, 12, 6, 23))
        # Axes
        pygame.draw.line(icon_surf, WHITE, (6, 35), (32, 35), 2)
        pygame.draw.line(icon_surf, WHITE, (6, 10), (6, 35), 2)
    elif game_type == "leaderboard":
        pygame.draw.rect(icon_surf, (255, 204, 0), (center-6, center-8, 12, 10), border_radius=1)
        pygame.draw.polygon(icon_surf, (255, 204, 0), [(center, center-10), (center-4, center-6), (center+4, center-6)])
        pygame.draw.rect(icon_surf, (255, 159, 10), (center-8, center+2, 16, 6), border_radius=1)
    elif game_type == "quit":
        pygame.draw.circle(icon_surf, (255, 59, 48), (center, center), 14, 3)
        pygame.draw.line(icon_surf, (255, 59, 48), (center-6, center-6), (center+6, center+6), 3)
        pygame.draw.line(icon_surf, (255, 59, 48), (center+6, center-6), (center-6, center+6), 3)
    
    return icon_surf


class Button:
    """iOS glassmorphism button"""
    
    def __init__(self, x, y, width, height, text, game_type, color, hover_color):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.game_type = game_type
        self.is_hovered = False
        self.scale = 1.0
        self.icon = draw_game_icon(pygame.Surface((40, 40), pygame.SRCALPHA), game_type)
        
    def draw(self, screen, font):
        # Smooth scale animation
        target_scale = 1.02 if self.is_hovered else 1.0
        self.scale += (target_scale - self.scale) * 0.15
        
        offset = int((self.rect.width * (self.scale - 1)) / 2)
        anim_rect = self.rect.inflate(offset * 2, offset * 2)
        
        # iOS glassmorphism effect
        glass_surf = pygame.Surface((anim_rect.width, anim_rect.height), pygame.SRCALPHA)
        
        # Multi-layer glass with gradient
        for i in range(glass_surf.get_height()):
            alpha_top = 95 if self.is_hovered else 75
            alpha_bottom = 60 if self.is_hovered else 45
            alpha = int(alpha_top - (alpha_top - alpha_bottom) * (i / glass_surf.get_height()))
            
            brightness = 45 if self.is_hovered else 35
            color = (brightness, brightness, brightness + 5, alpha)
            pygame.draw.line(glass_surf, color, (0, i), (glass_surf.get_width(), i))
        
        # Perfect rounded corners
        mask = pygame.Surface((anim_rect.width, anim_rect.height), pygame.SRCALPHA)
        pygame.draw.rect(mask, (255, 255, 255, 255), mask.get_rect(), border_radius=16)
        glass_surf.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
        
        screen.blit(glass_surf, anim_rect)
        
        # Subtle border glow
        border_color = (100, 100, 110, 180) if not self.is_hovered else (130, 140, 160, 220)
        pygame.draw.rect(screen, border_color, anim_rect, 1, border_radius=16)
        
        # Inner light reflection (top edge)
        reflection = pygame.Surface((anim_rect.width - 8, 30), pygame.SRCALPHA)
        for i in range(30):
            alpha = int(50 * (1 - i / 30))
            pygame.draw.line(reflection, (255, 255, 255, alpha), (0, i), (reflection.get_width(), i))
        
        refl_mask = pygame.Surface((reflection.get_width(), 30), pygame.SRCALPHA)
        pygame.draw.rect(refl_mask, (255, 255, 255, 255), refl_mask.get_rect(), border_radius=12)
        reflection.blit(refl_mask, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
        
        screen.blit(reflection, (anim_rect.x + 4, anim_rect.y + 4))
        
        # Icon with subtle shadow
        icon_x = anim_rect.x + 20
        icon_y = anim_rect.centery - 20
        
        # Icon shadow
        shadow_icon = self.icon.copy()
        shadow_icon.fill((0, 0, 0, 60), special_flags=pygame.BLEND_RGBA_MULT)
        screen.blit(shadow_icon, (icon_x + 1, icon_y + 1))
        
        screen.blit(self.icon, (icon_x, icon_y))
        
        # Text
        text_x = anim_rect.x + 70
        text_y = anim_rect.centery - 14
        
        # Text shadow
        shadow = font.render(self.text, True, (0, 0, 0))
        shadow.set_alpha(120)
        screen.blit(shadow, (text_x + 1, text_y + 1))
        
        # Text color
        text_color = (255, 255, 255) if self.is_hovered else (235, 235, 240)
        text_surf = font.render(self.text, True, text_color)
        screen.blit(text_surf, (text_x, text_y))
        
    def update(self, mouse_pos):
        was_hovered = self.is_hovered
        self.is_hovered = self.rect.collidepoint(mouse_pos)
        if self.is_hovered and not was_hovered:
            try:
                from utils.sounds import play_sound
                play_sound('menu_hover')
            except:
                pass
        
    def is_clicked(self, mouse_pos, mouse_pressed):
        if self.rect.collidepoint(mouse_pos) and mouse_pressed[0]:
            try:
                from utils.sounds import play_sound
                play_sound('menu_select')
            except:
                pass
            return True
        return False


class Menu:
    """iOS-style glassmorphism menu"""
    
    def __init__(self, screen_width, screen_height):
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.buttons = []
        self.particles = []
        self.create_particles()
        self.time = 0
        
    def create_particles(self):
        """Subtle floating particles"""
        for _ in range(80):
            self.particles.append({
                'x': random.randint(0, self.screen_width),
                'y': random.randint(0, self.screen_height),
                'speed': random.uniform(0.1, 0.3),
                'size': random.randint(1, 3),
                'alpha': random.randint(30, 80),
                'pulse_offset': random.uniform(0, 6.28)
            })
        
    def add_button(self, text, callback):
        game_types = {
            "Snake Game": "snake",
            "Pong": "pong",
            "Space Shooter": "space_shooter",
            "Breakout": "breakout",
            "Tetris": "tetris",
            "Flappy Bird": "flappy",
            "Analytics": "analytics",
            "Leaderboard": "leaderboard",
            "Quit": "quit"
        }
        game_type = game_types.get(text, "snake")
        
        button_width = 420
        button_height = 62
        x = (self.screen_width - button_width) // 2
        y = 150 + len(self.buttons) * 80
        
        button = Button(x, y, button_width, button_height, text, game_type, None, None)
        self.buttons.append({'button': button, 'callback': callback})
        
    def draw(self, screen, font, title_font):
        """Draw iOS-style menu"""
        self.time += 0.005
        
        # Dark gradient background (iOS style)
        for y in range(self.screen_height):
            blend = y / self.screen_height
            r = int(10 * (1 - blend) + 25 * blend)
            g = int(10 * (1 - blend) + 25 * blend)
            b = int(15 * (1 - blend) + 35 * blend)
            pygame.draw.line(screen, (r, g, b), (0, y), (self.screen_width, y))
        
        # Subtle particles
        for p in self.particles:
            pulse = math.sin(self.time * 2 + p['pulse_offset'])
            alpha = int(p['alpha'] + 20 * pulse)
            
            particle_surf = pygame.Surface((p['size']*2, p['size']*2), pygame.SRCALPHA)
            color = (100, 100, 130, alpha)
            pygame.draw.circle(particle_surf, color, (p['size'], p['size']), p['size'])
            screen.blit(particle_surf, (int(p['x']) - p['size'], int(p['y']) - p['size']))
            
            p['y'] = (p['y'] + p['speed']) % self.screen_height
        
        # Title with iOS-style blur effect
        title_text = "PYTHON GAMING ARCADE"
        
        # Subtle glow
        for offset in range(4, 0, -1):
            glow_surf = title_font.render(title_text, True, (80, 120, 200))
            glow_surf.set_alpha(20)
            glow_rect = glow_surf.get_rect(center=(self.screen_width//2, 70))
            screen.blit(glow_surf, (glow_rect.x - offset, glow_rect.y - offset))
        
        # Main title
        title_surf = title_font.render(title_text, True, (245, 245, 250))
        title_rect = title_surf.get_rect(center=(self.screen_width//2, 70))
        screen.blit(title_surf, title_rect)
        
        # Draw buttons
        for item in self.buttons:
            item['button'].draw(screen, font)
            
    def update(self, mouse_pos):
        for item in self.buttons:
            item['button'].update(mouse_pos)
            
    def handle_click(self, mouse_pos, mouse_pressed):
        for item in self.buttons:
            if item['button'].is_clicked(mouse_pos, mouse_pressed):
                return item['callback']
        return None
