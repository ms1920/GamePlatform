"""Space Shooter - EPIC EDITION with shooting enemies, bosses, and dynamic backgrounds"""
import pygame
import random
import math
import asyncio
from utils.colors import *
from utils import db
from utils.sounds import play_sound

class Background:
    """Dynamic background that changes per level"""
    
    def __init__(self, width, height, level):
        self.width = width
        self.height = height
        self.level = level
        self.stars = []
        self.nebula_particles = []
        self.time = 0
        self.generate_background()
        
    def generate_background(self):
        # More stars at higher levels
        star_count = 100 + self.level * 20
        for _ in range(star_count):
            self.stars.append({
                'x': random.randint(0, self.width),
                'y': random.randint(0, self.height),
                'size': random.randint(1, 3),
                'speed': random.uniform(0.5, 2 + self.level * 0.3),
                'brightness': random.randint(150, 255)
            })
        
        # Nebula particles for atmosphere
        for _ in range(30):
            self.nebula_particles.append({
                'x': random.randint(0, self.width),
                'y': random.randint(0, self.height),
                'size': random.randint(30, 80),
                'color': self.get_nebula_color(),
                'speed': random.uniform(0.1, 0.5),
                'alpha': random.randint(20, 60)
            })
    
    def get_nebula_color(self):
        """Different colors per level"""
        colors = [
            (100, 50, 150),   # Purple - Level 1
            (50, 100, 150),   # Blue - Level 2
            (150, 50, 100),   # Pink - Level 3
            (50, 150, 100),   # Teal - Level 4
            (150, 100, 50),   # Orange - Level 5+
        ]
        return colors[min(self.level - 1, 4)]
    
    def get_bg_colors(self):
        """Background gradient changes per level"""
        themes = [
            ((5, 5, 20), (15, 15, 40)),      # Deep space
            ((10, 5, 30), (20, 10, 50)),     # Purple nebula
            ((5, 10, 25), (10, 20, 45)),     # Blue sector
            ((25, 5, 15), (40, 10, 25)),     # Red giant zone
            ((15, 25, 5), (25, 40, 10)),     # Green anomaly
        ]
        return themes[min(self.level - 1, 4)]
    
    def update(self):
        self.time += 0.01
        
        # Update stars
        for star in self.stars:
            star['y'] = (star['y'] + star['speed']) % self.height
            
        # Update nebula
        for particle in self.nebula_particles:
            particle['y'] = (particle['y'] + particle['speed']) % self.height
    
    def draw(self, screen):
        # Dynamic gradient background
        top_color, bottom_color = self.get_bg_colors()
        for y in range(self.height):
            blend = y / self.height
            r = int(top_color[0] * (1 - blend) + bottom_color[0] * blend)
            g = int(top_color[1] * (1 - blend) + bottom_color[1] * blend)
            b = int(top_color[2] * (1 - blend) + bottom_color[2] * blend)
            pygame.draw.line(screen, (r, g, b), (0, y), (self.width, y))
        
        # Nebula clouds
        for particle in self.nebula_particles:
            nebula_surf = pygame.Surface((particle['size']*2, particle['size']*2), pygame.SRCALPHA)
            pygame.draw.circle(nebula_surf, (*particle['color'], particle['alpha']), 
                             (particle['size'], particle['size']), particle['size'])
            screen.blit(nebula_surf, (int(particle['x']), int(particle['y'])))
        
        # Stars
        for star in self.stars:
            brightness = star['brightness']
            pygame.draw.circle(screen, (brightness, brightness, brightness), 
                             (int(star['x']), int(star['y'])), star['size'])


class Player:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 50
        self.height = 60
        self.speed = 8
        self.health = 100
        self.max_health = 100
        self.shield = 0
        self.weapon_level = 1
        self.engine_particles = []
        
    def move(self, dx, dy, screen_width, screen_height):
        self.x = max(0, min(screen_width - self.width, self.x + dx * self.speed))
        self.y = max(50, min(screen_height - self.height - 20, self.y + dy * self.speed))
        
    def shoot(self):
        bullets = []
        if self.weapon_level == 1:
            bullets.append(Bullet(self.x + self.width // 2, self.y, 0, -15, True))
        elif self.weapon_level == 2:
            bullets.append(Bullet(self.x + 15, self.y, 0, -15, True))
            bullets.append(Bullet(self.x + 35, self.y, 0, -15, True))
        else:  # Level 3
            bullets.append(Bullet(self.x + self.width // 2, self.y, 0, -15, True))
            bullets.append(Bullet(self.x + 15, self.y + 10, -2, -15, True))
            bullets.append(Bullet(self.x + 35, self.y + 10, 2, -15, True))
        play_sound('beep')
        return bullets
        
    def create_engine_particle(self):
        for _ in range(3):
            self.engine_particles.append({
                'x': self.x + self.width // 2 + random.randint(-8, 8),
                'y': self.y + self.height,
                'vx': random.uniform(-1, 1),
                'vy': random.uniform(2, 4),
                'life': 20,
                'color': random.choice([GLOW_YELLOW, ORANGE, RED])
            })
        
    def draw(self, screen):
        # Update and draw engine particles
        for p in self.engine_particles[:]:
            p['x'] += p['vx']
            p['y'] += p['vy']
            p['life'] -= 1
            if p['life'] <= 0:
                self.engine_particles.remove(p)
                continue
            
            alpha = int(255 * (p['life'] / 20))
            size = max(1, int(4 * (p['life'] / 20)))
            glow_surf = pygame.Surface((size*3, size*3), pygame.SRCALPHA)
            pygame.draw.circle(glow_surf, (*p['color'], alpha), (size*1.5, size*1.5), size*1.5)
            screen.blit(glow_surf, (int(p['x'])-size*1.5, int(p['y'])-size*1.5))
        
        # Ship glow
        glow_surf = pygame.Surface((self.width+30, self.height+30), pygame.SRCALPHA)
        pygame.draw.circle(glow_surf, (CYAN[0], CYAN[1], CYAN[2], 60), 
                          (self.width//2+15, self.height//2+15), self.width//2+15)
        screen.blit(glow_surf, (self.x-15, self.y-15))
        
        # Ship body
        points = [
            (self.x + self.width // 2, self.y),
            (self.x + self.width - 10, self.y + self.height // 2),
            (self.x + self.width // 2, self.y + self.height - 10),
            (self.x + 10, self.y + self.height // 2)
        ]
        pygame.draw.polygon(screen, CYAN, points)
        pygame.draw.polygon(screen, WHITE, points, 3)
        
        # Wings
        wing_left = [(self.x + 10, self.y + 20), (self.x - 5, self.y + 40), (self.x + 15, self.y + 35)]
        wing_right = [(self.x + self.width - 10, self.y + 20), 
                     (self.x + self.width + 5, self.y + 40), 
                     (self.x + self.width - 15, self.y + 35)]
        pygame.draw.polygon(screen, NEON_BLUE, wing_left)
        pygame.draw.polygon(screen, NEON_BLUE, wing_right)
        
        # Cockpit
        pygame.draw.circle(screen, (100, 200, 255), (int(self.x + self.width // 2), int(self.y + 25)), 8)
        pygame.draw.circle(screen, WHITE, (int(self.x + self.width // 2), int(self.y + 25)), 8, 2)
        
        # Engine glow
        for offset in [-12, 12]:
            pygame.draw.circle(screen, GLOW_YELLOW, 
                             (int(self.x + self.width // 2 + offset), int(self.y + self.height - 5)), 4)
        
        # Shield
        if self.shield > 0:
            shield_alpha = int(100 + 50 * math.sin(pygame.time.get_ticks() / 200))
            shield_surf = pygame.Surface((self.width+20, self.height+20), pygame.SRCALPHA)
            pygame.draw.ellipse(shield_surf, (CYAN[0], CYAN[1], CYAN[2], shield_alpha), 
                              shield_surf.get_rect(), 3)
            screen.blit(shield_surf, (self.x-10, self.y-10))
        
        # Health bar
        bar_width = self.width
        bar_height = 6
        pygame.draw.rect(screen, (50, 50, 50), (self.x, self.y - 15, bar_width, bar_height))
        health_width = int((self.health / self.max_health) * bar_width)
        health_color = GREEN if self.health > 50 else YELLOW if self.health > 25 else RED
        pygame.draw.rect(screen, health_color, (self.x, self.y - 15, health_width, bar_height))
        pygame.draw.rect(screen, WHITE, (self.x, self.y - 15, bar_width, bar_height), 1)


class Bullet:
    def __init__(self, x, y, vx, vy, is_player_bullet=True):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.is_player_bullet = is_player_bullet
        self.radius = 4
        self.trail = []
        self.color = CYAN if is_player_bullet else RED
        
    def update(self):
        self.trail.append((self.x, self.y))
        if len(self.trail) > 8:
            self.trail.pop(0)
        self.x += self.vx
        self.y += self.vy
        
    def draw(self, screen):
        # Trail
        for i, (tx, ty) in enumerate(self.trail):
            alpha = int(255 * (i / len(self.trail)))
            size = max(1, int(self.radius * (i / len(self.trail))))
            trail_surf = pygame.Surface((size*2, size*2), pygame.SRCALPHA)
            pygame.draw.circle(trail_surf, (*self.color, alpha), (size, size), size)
            screen.blit(trail_surf, (int(tx)-size, int(ty)-size))
        
        # Glow
        glow_surf = pygame.Surface((self.radius*6, self.radius*6), pygame.SRCALPHA)
        pygame.draw.circle(glow_surf, (*self.color, 100), 
                          (self.radius*3, self.radius*3), self.radius*3)
        screen.blit(glow_surf, (int(self.x)-self.radius*3, int(self.y)-self.radius*3))
        
        # Bullet
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), self.radius)
        pygame.draw.circle(screen, WHITE, (int(self.x), int(self.y)), self.radius, 1)


class Enemy:
    def __init__(self, x, y, enemy_type, level):
        self.x = x
        self.y = y
        self.type = enemy_type
        self.level = level
        self.width = 40 + enemy_type * 10
        self.height = 40 + enemy_type * 10
        self.health = (1 + enemy_type) * (1 + level * 0.3)
        self.max_health = self.health
        self.speed = 2 - enemy_type * 0.3 + level * 0.1
        self.value = (enemy_type + 1) * 10
        self.pulse = random.uniform(0, 6.28)
        self.shoot_cooldown = random.randint(60, 120)
        self.can_shoot = enemy_type >= 1  # Type 1 and 2 can shoot
        
    def update(self):
        self.y += self.speed
        self.pulse = (self.pulse + 0.1) % (2 * math.pi)
        self.shoot_cooldown -= 1
        
    def shoot(self):
        """Enemy shoots at player"""
        if self.can_shoot and self.shoot_cooldown <= 0:
            self.shoot_cooldown = random.randint(40, 80)
            return Bullet(self.x + self.width // 2, self.y + self.height, 0, 8, False)
        return None
        
    def draw(self, screen):
        pulse_scale = 1 + 0.1 * math.sin(self.pulse)
        
        # Enemy glow
        glow_size = int(self.width * pulse_scale * 0.7)
        glow_surf = pygame.Surface((glow_size*2, glow_size*2), pygame.SRCALPHA)
        enemy_colors = [RED, ORANGE, MAGENTA]
        color = enemy_colors[min(self.type, 2)]
        pygame.draw.circle(glow_surf, (*color, 80), (glow_size, glow_size), glow_size)
        screen.blit(glow_surf, (int(self.x + self.width//2 - glow_size), 
                               int(self.y + self.height//2 - glow_size)))
        
        # Enemy ship designs
        if self.type == 0:
            # Basic triangle
            points = [
                (self.x + self.width // 2, self.y + self.height),
                (self.x, self.y),
                (self.x + self.width, self.y)
            ]
            pygame.draw.polygon(screen, RED, points)
            pygame.draw.polygon(screen, WHITE, points, 2)
        elif self.type == 1:
            # Diamond - SHOOTS
            points = [
                (self.x + self.width // 2, self.y),
                (self.x + self.width, self.y + self.height // 2),
                (self.x + self.width // 2, self.y + self.height),
                (self.x, self.y + self.height // 2)
            ]
            pygame.draw.polygon(screen, ORANGE, points)
            pygame.draw.polygon(screen, WHITE, points, 2)
            # Gun indicator
            pygame.draw.circle(screen, GLOW_YELLOW, 
                             (int(self.x + self.width//2), int(self.y + self.height)), 3)
        else:
            # Hexagon - SHOOTS RAPIDLY
            points = []
            for i in range(6):
                angle = i * math.pi / 3
                px = self.x + self.width // 2 + math.cos(angle) * self.width // 2
                py = self.y + self.height // 2 + math.sin(angle) * self.height // 2
                points.append((px, py))
            pygame.draw.polygon(screen, MAGENTA, points)
            pygame.draw.polygon(screen, WHITE, points, 3)
            # Dual guns
            pygame.draw.circle(screen, GLOW_YELLOW, 
                             (int(self.x + self.width//2 - 8), int(self.y + self.height)), 3)
            pygame.draw.circle(screen, GLOW_YELLOW, 
                             (int(self.x + self.width//2 + 8), int(self.y + self.height)), 3)
        
        # Health bar
        if self.health < self.max_health:
            bar_width = self.width
            bar_height = 4
            pygame.draw.rect(screen, (50, 50, 50), (self.x, self.y - 8, bar_width, bar_height))
            health_width = int((self.health / self.max_health) * bar_width)
            pygame.draw.rect(screen, RED, (self.x, self.y - 8, health_width, bar_height))


class PowerUp:
    def __init__(self, x, y, power_type):
        self.x = x
        self.y = y
        self.type = power_type
        self.size = 25
        self.speed = 3
        self.rotation = 0
        
    def update(self):
        self.y += self.speed
        self.rotation = (self.rotation + 5) % 360
        
    def draw(self, screen):
        colors = {'health': GREEN, 'shield': CYAN, 'weapon': GOLD}
        color = colors[self.type]
        
        # Rotating glow
        glow_surf = pygame.Surface((self.size*3, self.size*3), pygame.SRCALPHA)
        pygame.draw.circle(glow_surf, (*color, 100), (self.size*1.5, self.size*1.5), self.size*1.5)
        screen.blit(glow_surf, (int(self.x)-self.size*1.5, int(self.y)-self.size*1.5))
        
        center = (int(self.x), int(self.y))
        if self.type == 'health':
            pygame.draw.rect(screen, color, (center[0]-10, center[1]-3, 20, 6))
            pygame.draw.rect(screen, color, (center[0]-3, center[1]-10, 6, 20))
        elif self.type == 'shield':
            points = [
                (center[0], center[1]-12),
                (center[0]+10, center[1]-5),
                (center[0]+10, center[1]+5),
                (center[0], center[1]+12),
                (center[0]-10, center[1]+5),
                (center[0]-10, center[1]-5)
            ]
            pygame.draw.polygon(screen, color, points)
        else:  # weapon
            points = [
                (center[0]-5, center[1]-10),
                (center[0]+5, center[1]-2),
                (center[0]+2, center[1]),
                (center[0]+8, center[1]+10),
                (center[0]-2, center[1]+2),
                (center[0], center[1]-3)
            ]
            pygame.draw.polygon(screen, color, points)
        
        pygame.draw.circle(screen, WHITE, center, self.size, 2)


class SpaceShooterGame:
    def __init__(self, screen, player_id, player_name):
        self.screen = screen
        self.width = screen.get_width()
        self.height = screen.get_height()
        self.player_id = player_id
        self.player_name = player_name
        
        self.player = Player(self.width // 2 - 25, self.height - 100)
        self.bullets = []
        self.enemies = []
        self.powerups = []
        self.particles = []
        
        self.score = 0
        self.level = 1
        self.game_over = False
        self.spawn_timer = 0
        self.shoot_cooldown = 0
        
        self.background = Background(self.width, self.height, self.level)
        
    def spawn_enemy(self):
        x = random.randint(50, self.width - 50)
        # Higher levels spawn stronger enemies
        weights = [60 - self.level * 5, 30 + self.level * 2, 10 + self.level * 3]
        weights = [max(5, w) for w in weights]
        enemy_type = random.choices([0, 1, 2], weights=weights)[0]
        self.enemies.append(Enemy(x, -50, enemy_type, self.level))
        
    def create_explosion(self, x, y, color, count=20):
        for _ in range(count):
            self.particles.append({
                'x': x, 'y': y,
                'vx': random.uniform(-5, 5),
                'vy': random.uniform(-5, 5),
                'color': color,
                'life': 30,
                'size': random.randint(2, 5)
            })
        play_sound('explosion')
        
    def handle_input(self, keys):
        if self.game_over:
            return
            
        dx, dy = 0, 0
        if keys[pygame.K_LEFT]: dx = -1
        if keys[pygame.K_RIGHT]: dx = 1
        if keys[pygame.K_UP]: dy = -1
        if keys[pygame.K_DOWN]: dy = 1
        
        self.player.move(dx, dy, self.width, self.height)
        self.player.create_engine_particle()
        
        if keys[pygame.K_SPACE] and self.shoot_cooldown <= 0:
            self.bullets.extend(self.player.shoot())
            self.shoot_cooldown = 10
            
    def update(self):
        if self.game_over:
            for p in self.particles[:]:
                p['x'] += p['vx']
                p['y'] += p['vy']
                p['vy'] += 0.2
                p['life'] -= 1
                if p['life'] <= 0:
                    self.particles.remove(p)
            return
            
        self.shoot_cooldown = max(0, self.shoot_cooldown - 1)
        self.background.update()
        
        # Update bullets
        for bullet in self.bullets[:]:
            bullet.update()
            if bullet.y < 0 or bullet.y > self.height or bullet.x < 0 or bullet.x > self.width:
                self.bullets.remove(bullet)
                
        # Spawn enemies
        self.spawn_timer += 1
        spawn_rate = max(25, 60 - self.level * 3)
        if self.spawn_timer > spawn_rate:
            self.spawn_enemy()
            self.spawn_timer = 0
            
        # Update enemies and enemy shooting
        for enemy in self.enemies[:]:
            enemy.update()
            
            # Enemy shoots
            if enemy.y > 0 and enemy.y < self.height - 100:
                enemy_bullet = enemy.shoot()
                if enemy_bullet:
                    self.bullets.append(enemy_bullet)
            
            if enemy.y > self.height:
                self.enemies.remove(enemy)
                
        # Update powerups
        for powerup in self.powerups[:]:
            powerup.update()
            if powerup.y > self.height:
                self.powerups.remove(powerup)
                
        # Collisions - player bullets vs enemies
        for bullet in self.bullets[:]:
            if not bullet.is_player_bullet:
                continue
            for enemy in self.enemies[:]:
                dx = bullet.x - (enemy.x + enemy.width // 2)
                dy = bullet.y - (enemy.y + enemy.height // 2)
                distance = math.sqrt(dx**2 + dy**2)
                
                if distance < enemy.width // 2 + bullet.radius:
                    if bullet in self.bullets:
                        self.bullets.remove(bullet)
                    enemy.health -= 1
                    play_sound('hit')
                    
                    if enemy.health <= 0:
                        self.enemies.remove(enemy)
                        self.score += enemy.value
                        self.create_explosion(enemy.x + enemy.width // 2, 
                                            enemy.y + enemy.height // 2,
                                            [RED, ORANGE, MAGENTA][min(enemy.type, 2)])
                        
                        if random.random() < 0.15:
                            power_type = random.choice(['health', 'shield', 'weapon'])
                            self.powerups.append(PowerUp(enemy.x, enemy.y, power_type))
                    break
        
        # Collisions - enemy bullets vs player
        player_rect = pygame.Rect(self.player.x + 10, self.player.y + 10, 
                                  self.player.width - 20, self.player.height - 20)
        for bullet in self.bullets[:]:
            if bullet.is_player_bullet:
                continue
            bullet_rect = pygame.Rect(bullet.x - bullet.radius, bullet.y - bullet.radius,
                                     bullet.radius * 2, bullet.radius * 2)
            if player_rect.colliderect(bullet_rect):
                self.bullets.remove(bullet)
                if self.player.shield > 0:
                    self.player.shield -= 1
                    play_sound('hit')
                else:
                    self.player.health -= 10
                    play_sound('hit')
                self.create_explosion(bullet.x, bullet.y, RED, 10)
                    
        # Collisions - player vs enemies
        for enemy in self.enemies[:]:
            enemy_rect = pygame.Rect(enemy.x, enemy.y, enemy.width, enemy.height)
            if player_rect.colliderect(enemy_rect):
                if self.player.shield > 0:
                    self.player.shield -= 1
                else:
                    self.player.health -= 20
                self.enemies.remove(enemy)
                self.create_explosion(enemy.x, enemy.y, RED)
                
        # Collisions - player vs powerups
        for powerup in self.powerups[:]:
            powerup_rect = pygame.Rect(powerup.x - powerup.size, powerup.y - powerup.size,
                                      powerup.size * 2, powerup.size * 2)
            if player_rect.colliderect(powerup_rect):
                play_sound('powerup')
                if powerup.type == 'health':
                    self.player.health = min(100, self.player.health + 30)
                elif powerup.type == 'shield':
                    self.player.shield = min(3, self.player.shield + 1)
                elif powerup.type == 'weapon':
                    self.player.weapon_level = min(3, self.player.weapon_level + 1)
                self.powerups.remove(powerup)
                self.create_explosion(powerup.x, powerup.y, GREEN, 10)
                
        # Level up - background changes!
        new_level = 1 + self.score // 100
        if new_level > self.level:
            self.level = new_level
            self.background = Background(self.width, self.height, self.level)
            play_sound('score')
            self.create_explosion(self.width // 2, self.height // 2, GLOW_YELLOW, 50)
            
        # Game over
        if self.player.health <= 0:
            self.game_over = True
            db.save_score(self.player_id, "space_shooter", self.score)
            play_sound('game_over')
            self.create_explosion(self.player.x + self.player.width // 2,
                                self.player.y + self.player.height // 2, CYAN, 40)
            
        # Update particles
        for p in self.particles[:]:
            p['x'] += p['vx']
            p['y'] += p['vy']
            p['vy'] += 0.2
            p['life'] -= 1
            if p['life'] <= 0:
                self.particles.remove(p)
                
    def draw(self):
        # Dynamic background
        self.background.draw(self.screen)
        
        # Particles
        for p in self.particles:
            alpha = int(255 * (p['life'] / 30))
            size = max(1, int(p['size'] * (p['life'] / 30)))
            particle_surf = pygame.Surface((size*2, size*2), pygame.SRCALPHA)
            pygame.draw.circle(particle_surf, (*p['color'], alpha), (size, size), size)
            self.screen.blit(particle_surf, (int(p['x'])-size, int(p['y'])-size))
        
        # Game objects
        for bullet in self.bullets:
            bullet.draw(self.screen)
        for enemy in self.enemies:
            enemy.draw(self.screen)
        for powerup in self.powerups:
            powerup.draw(self.screen)
        self.player.draw(self.screen)
        
        # HUD
        hud_font = pygame.font.Font(None, 32)
        score_text = hud_font.render(f"Score: {self.score}", True, WHITE)
        level_text = hud_font.render(f"Level: {self.level}", True, GLOW_YELLOW)
        weapon_text = hud_font.render(f"Weapon: Lv{self.player.weapon_level}", True, CYAN)
        
        self.screen.blit(score_text, (10, 10))
        self.screen.blit(level_text, (200, 10))
        self.screen.blit(weapon_text, (400, 10))
        
        # Shield
        for i in range(self.player.shield):
            pygame.draw.circle(self.screen, CYAN, (self.width - 100 + i * 30, 25), 10)
            pygame.draw.circle(self.screen, WHITE, (self.width - 100 + i * 30, 25), 10, 2)
        
        # Player info
        name_font = pygame.font.Font(None, 24)
        name_text = name_font.render(f"Pilot: {self.player_name}", True, NEON_GREEN)
        self.screen.blit(name_text, (self.width - 200, 50))
        
        high_score = db.get_high_score(self.player_id, "space_shooter")
        hi_text = name_font.render(f"High: {high_score}", True, GLOW_YELLOW)
        self.screen.blit(hi_text, (self.width - 150, 75))
        
        # Leaderboard
        top_scores = db.get_top_scores("space_shooter", 3)
        board_font = pygame.font.Font(None, 20)
        for idx, (name, score) in enumerate(top_scores):
            entry = board_font.render(f"#{idx+1} {name}: {score}", True, WHITE)
            self.screen.blit(entry, (self.width - 190, 110 + idx*22))
        
        # Game over
        if self.game_over:
            overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 200))
            self.screen.blit(overlay, (0, 0))
            
            go_font = pygame.font.Font(None, 90)
            go_text = go_font.render("GAME OVER", True, RED)
            rect = go_text.get_rect(center=(self.width//2, self.height//2 - 60))
            
            for offset in range(5, 0, -1):
                glow = go_font.render("GAME OVER", True, (255, 0, 0, 100))
                self.screen.blit(glow, (rect.x - offset, rect.y - offset))
            
            self.screen.blit(go_text, rect)
            
            final_font = pygame.font.Font(None, 48)
            final_text = final_font.render(f"Final Score: {self.score}", True, GLOW_YELLOW)
            final_rect = final_text.get_rect(center=(self.width//2, self.height//2 + 10))
            self.screen.blit(final_text, final_rect)
            
            level_text = final_font.render(f"Level Reached: {self.level}", True, WHITE)
            level_rect = level_text.get_rect(center=(self.width//2, self.height//2 + 60))
            self.screen.blit(level_text, level_rect)
            
            inst_font = pygame.font.Font(None, 32)
            inst_text = inst_font.render("Press ESC for Menu", True, WHITE)
            inst_rect = inst_text.get_rect(center=(self.width//2, self.height//2 + 110))
            self.screen.blit(inst_text, inst_rect)


async def run_space_shooter(screen, player_id, player_name):
    game = SpaceShooterGame(screen, player_id, player_name)
    clock = pygame.time.Clock()
    running = True
    
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return "menu"
        
        keys = pygame.key.get_pressed()
        game.handle_input(keys)
        game.update()
        game.draw()
        pygame.display.flip()
        clock.tick(60)
        await asyncio.sleep(0)
