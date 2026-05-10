"""
Python Gaming Platform - iOS Glassmorphism Edition - COMPLETE WITH ANALYTICS
"""
import asyncio
import pygame
import sys
from utils.colors import *
from utils.menu import Menu
from utils import db
from utils.sounds import get_sound_engine
from games.snake import run_snake
from games.pong import run_pong
from games.space_shooter import run_space_shooter
from games.breakout import run_breakout
from games.tetris import run_tetris
from games.flappy import run_flappy

SCREEN_WIDTH = 1024
SCREEN_HEIGHT = 850
FPS = 60


def draw_glass_panel(surface, rect, alpha=85):
    """Draw glassmorphism panel"""
    glass_surf = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
    
    for i in range(rect.height):
        blend = i / rect.height
        brightness = int(35 + 10 * blend)
        color = (brightness, brightness, brightness + 5, alpha - int(20 * blend))
        pygame.draw.line(glass_surf, color, (0, i), (rect.width, i))
    
    mask = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
    pygame.draw.rect(mask, (255, 255, 255, 255), mask.get_rect(), border_radius=16)
    glass_surf.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
    
    surface.blit(glass_surf, rect)
    pygame.draw.rect(surface, GLASS_BORDER, rect, 1, border_radius=16)


def prompt_player_name(screen, font):
    """Modern glassmorphism player name input"""
    name = ""
    input_active = True
    cursor_visible = True
    cursor_timer = 0
    
    while input_active:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN and len(name) > 0:
                    input_active = False
                elif event.key == pygame.K_BACKSPACE:
                    name = name[:-1]
                elif event.unicode.isprintable() and len(name) < 16:
                    name += event.unicode
        
        # Gradient background
        for y in range(SCREEN_HEIGHT):
            blend = y / SCREEN_HEIGHT
            r = int(10 * (1 - blend) + 25 * blend)
            g = int(10 * (1 - blend) + 25 * blend)
            b = int(15 * (1 - blend) + 35 * blend)
            pygame.draw.line(screen, (r, g, b), (0, y), (SCREEN_WIDTH, y))
        
        # Title
        title_font = pygame.font.Font(None, 56)
        title = title_font.render("WELCOME", True, TEXT_PRIMARY)
        title_rect = title.get_rect(center=(SCREEN_WIDTH//2, 200))
        screen.blit(title, title_rect)
        
        # Subtitle
        subtitle_font = pygame.font.Font(None, 28)
        subtitle = subtitle_font.render("Enter your name to continue", True, TEXT_SECONDARY)
        subtitle_rect = subtitle.get_rect(center=(SCREEN_WIDTH//2, 250))
        screen.blit(subtitle, subtitle_rect)
        
        # Input box with glassmorphism
        input_box = pygame.Rect(SCREEN_WIDTH//2 - 200, 320, 400, 70)
        draw_glass_panel(screen, input_box, alpha=95)
        
        # Cursor animation
        cursor_timer += 1
        if cursor_timer > 30:
            cursor_visible = not cursor_visible
            cursor_timer = 0
        
        # Name text
        name_font = pygame.font.Font(None, 42)
        name_text = name_font.render(name + ("|" if cursor_visible else ""), True, TEXT_PRIMARY)
        name_rect = name_text.get_rect(center=(input_box.centerx, input_box.centery))
        screen.blit(name_text, name_rect)
        
        # Hint
        hint_font = pygame.font.Font(None, 22)
        hint = hint_font.render("Press ENTER when ready", True, TEXT_TERTIARY)
        hint_rect = hint.get_rect(center=(SCREEN_WIDTH//2, 440))
        screen.blit(hint, hint_rect)
        
        pygame.display.flip()
        pygame.time.Clock().tick(60)
    
    return name


class GamePlatform:
    """Enhanced game platform with iOS glassmorphism"""
    
    def __init__(self):
        pygame.init()
        db.setup()
        
        self.sound_engine = get_sound_engine()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Python Gaming Arcade")
        self.clock = pygame.time.Clock()
        
        self.title_font = pygame.font.Font(None, 64)
        self.menu_font = pygame.font.Font(None, 38)
        self.info_font = pygame.font.Font(None, 24)
        
        self.player_name = prompt_player_name(self.screen, self.menu_font)
        self.player_id = db.register_player(self.player_name)
        
        self.menu = Menu(SCREEN_WIDTH, SCREEN_HEIGHT)
        self.setup_menu()
        self.current_state = "menu"
        self.running = True

    def setup_menu(self):
        """Setup main menu buttons"""
        self.menu.add_button("Snake Game", "snake")
        self.menu.add_button("Pong", "pong")
        self.menu.add_button("Space Shooter", "space_shooter")
        self.menu.add_button("Breakout", "breakout")
        self.menu.add_button("Tetris", "tetris")
        self.menu.add_button("Flappy Bird", "flappy")
        self.menu.add_button("Analytics", "analytics")
        self.menu.add_button("Leaderboard", "leaderboard")
        self.menu.add_button("Quit", "quit")

    async def run_menu(self):
        """Run the main menu"""
        mouse_pos = pygame.mouse.get_pos()
        mouse_pressed = pygame.mouse.get_pressed()
        
        self.menu.update(mouse_pos)
        selected = self.menu.handle_click(mouse_pos, mouse_pressed)
        
        if selected:
            if selected == "quit":
                self.running = False
            elif selected == "leaderboard":
                self.show_leaderboard()
            elif selected == "analytics":
                self.show_analytics()
            elif selected == "snake":
                result = await run_snake(self.screen, self.player_id, self.player_name)
                if result == "quit":
                    self.running = False
            elif selected == "pong":
                result = await run_pong(self.screen, self.player_id, self.player_name)
                if result == "quit":
                    self.running = False
            elif selected == "space_shooter":
                result = await run_space_shooter(self.screen, self.player_id, self.player_name)
                if result == "quit":
                    self.running = False
            elif selected == "breakout":
                result = await run_breakout(self.screen, self.player_id, self.player_name)
                if result == "quit":
                    self.running = False
            elif selected == "tetris":
                result = await run_tetris(self.screen, self.player_id, self.player_name)
                if result == "quit":
                    self.running = False
            elif selected == "flappy":
                result = await run_flappy(self.screen, self.player_id, self.player_name)
                if result == "quit":
                    self.running = False
        
        self.menu.draw(self.screen, self.menu_font, self.title_font)
        
        # Modern player badge (top-right) with drawn icon
        badge_width = 180
        badge_rect = pygame.Rect(SCREEN_WIDTH - badge_width - 20, 15, badge_width, 40)
        draw_glass_panel(self.screen, badge_rect, alpha=85)
        
        # Draw user icon (circle)
        icon_x = badge_rect.x + 15
        icon_y = badge_rect.centery
        pygame.draw.circle(self.screen, ACCENT_BLUE, (icon_x, icon_y), 12)
        pygame.draw.circle(self.screen, TEXT_PRIMARY, (icon_x, icon_y), 12, 2)
        # User head
        pygame.draw.circle(self.screen, TEXT_PRIMARY, (icon_x, icon_y - 2), 4)
        # User body
        pygame.draw.arc(self.screen, TEXT_PRIMARY, (icon_x - 6, icon_y + 2, 12, 10), 0, 3.14, 2)
        
        player_font = pygame.font.Font(None, 22)
        player_text = player_font.render(self.player_name, True, TEXT_PRIMARY)
        self.screen.blit(player_text, (badge_rect.x + 35, badge_rect.centery - 8))
        
        # Modern footer
        footer_font = pygame.font.Font(None, 20)
        footer = footer_font.render("Press ESC in games to return", True, TEXT_TERTIARY)
        footer_rect = footer.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 20))
        self.screen.blit(footer, footer_rect)

    def show_analytics(self):
        """Display player analytics with visual charts"""
        from utils.visualizations import ChartGenerator
        
        chart_gen = ChartGenerator()
        
        # Check if player has any data
        from utils.analytics import GameAnalytics
        analytics = GameAnalytics()
        df = analytics.get_player_stats_df(self.player_id)
        has_data = not df.empty
        analytics.close()
        
        if not has_data:
            # Show beautiful empty state instead
            self.show_analytics_empty_state()
            chart_gen.close()
            return
        
        # Pre-generate charts
        print("📊 Generating analytics charts...")
        charts = {
            'history': chart_gen.create_score_history_chart(self.player_id),
            'distribution': chart_gen.create_game_distribution_chart(self.player_id),
            'performance': chart_gen.create_performance_comparison_chart(self.player_id),
            'weekly': chart_gen.create_weekly_activity_chart(self.player_id),
        }
        
        current_chart = 'history'
        chart_names = list(charts.keys())
        chart_index = 0
        
        waiting = True
        
        while waiting:
            for event in pygame.event.get():
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        waiting = False
                    elif event.key == pygame.K_LEFT:
                        chart_index = (chart_index - 1) % len(chart_names)
                        current_chart = chart_names[chart_index]
                    elif event.key == pygame.K_RIGHT:
                        chart_index = (chart_index + 1) % len(chart_names)
                        current_chart = chart_names[chart_index]
                    elif event.key == pygame.K_e:
                        filename = chart_gen.analytics.export_player_data(self.player_id)
                        if filename:
                            print(f"✅ Data exported to {filename}")
                elif event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
            
            # Background gradient
            for y in range(SCREEN_HEIGHT):
                blend = y / SCREEN_HEIGHT
                r = int(10 * (1 - blend) + 25 * blend)
                g = int(10 * (1 - blend) + 25 * blend)
                b = int(15 * (1 - blend) + 35 * blend)
                pygame.draw.line(self.screen, (r, g, b), (0, y), (SCREEN_WIDTH, y))
            
            # Title
            title_font = pygame.font.Font(None, 56)
            title = title_font.render("📊 PLAYER ANALYTICS", True, TEXT_PRIMARY)
            title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 40))
            self.screen.blit(title, title_rect)
            
            # Chart navigation
            nav_font = pygame.font.Font(None, 28)
            chart_titles = {
                'history': 'Score History',
                'distribution': 'Game Distribution',
                'performance': 'Performance Comparison',
                'weekly': 'Weekly Activity'
            }
            nav_text = nav_font.render(f"◀  {chart_titles[current_chart]}  ▶", True, ACCENT_BLUE)
            nav_rect = nav_text.get_rect(center=(SCREEN_WIDTH // 2, 90))
            self.screen.blit(nav_text, nav_rect)
            
            # Display current chart
            if current_chart in charts and charts[current_chart]:
                chart_surface = charts[current_chart]
                chart_rect = chart_surface.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 20))
                self.screen.blit(chart_surface, chart_rect)
            
            # Instructions
            inst_font = pygame.font.Font(None, 20)
            instructions = [
                "← → to switch charts  |  E to export data  |  ESC to return"
            ]
            for i, inst in enumerate(instructions):
                inst_text = inst_font.render(inst, True, TEXT_TERTIARY)
                inst_rect = inst_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 30 - i*25))
                self.screen.blit(inst_text, inst_rect)
            
            pygame.display.flip()
            self.clock.tick(30)
        
        chart_gen.close()

    def show_analytics_empty_state(self):
        """Beautiful empty state for analytics"""
        waiting = True
        
        while waiting:
            for event in pygame.event.get():
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    waiting = False
                elif event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
            
            # Background gradient
            for y in range(SCREEN_HEIGHT):
                blend = y / SCREEN_HEIGHT
                r = int(10 * (1 - blend) + 25 * blend)
                g = int(10 * (1 - blend) + 25 * blend)
                b = int(15 * (1 - blend) + 35 * blend)
                pygame.draw.line(self.screen, (r, g, b), (0, y), (SCREEN_WIDTH, y))
            
            # Title
            title_font = pygame.font.Font(None, 56)
            title = title_font.render("📊 PLAYER ANALYTICS", True, TEXT_PRIMARY)
            title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 60))
            self.screen.blit(title, title_rect)
            
            # Glassmorphism card
            card_width = 600
            card_height = 400
            card_rect = pygame.Rect((SCREEN_WIDTH - card_width) // 2, 180, card_width, card_height)
            draw_glass_panel(self.screen, card_rect, alpha=95)
            
            # Icon - Big chart icon
            icon_y = card_rect.y + 80
            icon_size = 100
            icon_x = SCREEN_WIDTH // 2 - icon_size // 2
            
            # Draw chart bars icon
            bar_colors = [ACCENT_BLUE, ACCENT_GREEN, ACCENT_ORANGE, ACCENT_PURPLE]
            bar_heights = [40, 60, 50, 70]
            bar_width = 15
            spacing = 20
            
            start_x = icon_x + 10
            for i, (color, height) in enumerate(zip(bar_colors, bar_heights)):
                x = start_x + i * (bar_width + spacing)
                y = icon_y + icon_size - height
                pygame.draw.rect(self.screen, color, (x, y, bar_width, height), border_radius=3)
            
            # Main message
            msg_font = pygame.font.Font(None, 42)
            msg = msg_font.render("No Data Yet", True, TEXT_PRIMARY)
            msg_rect = msg.get_rect(center=(SCREEN_WIDTH // 2, card_rect.centery + 20))
            self.screen.blit(msg, msg_rect)
            
            # Subtitle
            sub_font = pygame.font.Font(None, 26)
            sub = sub_font.render("Play some games to see your stats!", True, TEXT_SECONDARY)
            sub_rect = sub.get_rect(center=(SCREEN_WIDTH // 2, card_rect.centery + 60))
            self.screen.blit(sub, sub_rect)
            
            # Game suggestions with glassmorphism
            suggestion_y = card_rect.centery + 110
            games = ["Snake", "Pong", "Breakout", "Tetris"]
            
            for i, game in enumerate(games):
                game_rect = pygame.Rect(
                    SCREEN_WIDTH // 2 - 220 + i * 110,
                    suggestion_y,
                    100,
                    40
                )
                
                # Mini glass panel
                mini_glass = pygame.Surface((100, 40), pygame.SRCALPHA)
                for j in range(40):
                    alpha = 60 + int(20 * (1 - j / 40))
                    pygame.draw.line(mini_glass, (50, 50, 60, alpha), (0, j), (100, j))
                
                mask = pygame.Surface((100, 40), pygame.SRCALPHA)
                pygame.draw.rect(mask, (255, 255, 255, 255), mask.get_rect(), border_radius=8)
                mini_glass.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
                
                self.screen.blit(mini_glass, game_rect)
                pygame.draw.rect(self.screen, (100, 100, 120, 150), game_rect, 1, border_radius=8)
                
                # Game name
                game_font = pygame.font.Font(None, 20)
                game_text = game_font.render(game, True, TEXT_PRIMARY)
                game_text_rect = game_text.get_rect(center=game_rect.center)
                self.screen.blit(game_text, game_text_rect)
            
            # Footer
            footer_font = pygame.font.Font(None, 22)
            footer = footer_font.render("Press ESC to return to menu", True, TEXT_TERTIARY)
            footer_rect = footer.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 40))
            self.screen.blit(footer, footer_rect)
            
            pygame.display.flip()
            self.clock.tick(30)

    def show_leaderboard(self):
        """Glassmorphism leaderboard with drawn icons"""
        waiting = True
        
        while waiting:
            for event in pygame.event.get():
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    waiting = False
                elif event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
            
            # Background
            for y in range(SCREEN_HEIGHT):
                blend = y / SCREEN_HEIGHT
                r = int(10 * (1 - blend) + 25 * blend)
                g = int(10 * (1 - blend) + 25 * blend)
                b = int(15 * (1 - blend) + 35 * blend)
                pygame.draw.line(self.screen, (r, g, b), (0, y), (SCREEN_WIDTH, y))
            
            # Title with trophy icon
            title_font = pygame.font.Font(None, 60)
            title = title_font.render("LEADERBOARD", True, TEXT_PRIMARY)
            title_rect = title.get_rect(center=(SCREEN_WIDTH // 2 + 20, 50))
            self.screen.blit(title, title_rect)
            
            # Draw trophy icon
            trophy_x = title_rect.x - 40
            trophy_y = 40
            pygame.draw.rect(self.screen, GOLD, (trophy_x - 8, trophy_y, 16, 12), border_radius=2)
            pygame.draw.polygon(self.screen, GOLD, [(trophy_x, trophy_y), (trophy_x - 6, trophy_y - 8), (trophy_x + 6, trophy_y - 8)])
            pygame.draw.rect(self.screen, ACCENT_ORANGE, (trophy_x - 10, trophy_y + 12, 20, 6), border_radius=2)
            
            # Games
            games = [
                ("snake", "Snake", SNAKE_GREEN),
                ("pong", "Pong", ACCENT_BLUE),
                ("space_shooter", "Space Shooter", CYAN),
                ("breakout", "Breakout", ACCENT_ORANGE),
                ("tetris", "Tetris", ACCENT_PURPLE),
                ("flappy", "Flappy Bird", ACCENT_YELLOW)
            ]
            
            start_y = 110
            col_width = 320
            
            for idx, (game_id, game_name, color) in enumerate(games):
                col = idx % 3
                row = idx // 3
                
                x = 30 + col * col_width
                y = start_y + row * 300
                
                card_rect = pygame.Rect(x, y, 300, 270)
                draw_glass_panel(self.screen, card_rect, alpha=90)
                
                # Game title
                title_font = pygame.font.Font(None, 30)
                game_title = title_font.render(game_name, True, color)
                game_title_rect = game_title.get_rect(center=(card_rect.centerx, card_rect.y + 25))
                self.screen.blit(game_title, game_title_rect)
                
                # Divider
                pygame.draw.line(self.screen, color, 
                               (card_rect.x + 20, card_rect.y + 48), 
                               (card_rect.right - 20, card_rect.y + 48), 2)
                
                # Top scores
                top_scores = db.get_top_scores(game_id, 3)
                score_font = pygame.font.Font(None, 22)
                
                if top_scores:
                    medal_colors = [GOLD, SILVER, (205, 127, 50)]  # Gold, Silver, Bronze
                    
                    for i, (name, score) in enumerate(top_scores):
                        score_y = card_rect.y + 70 + i * 60
                        
                        entry_rect = pygame.Rect(card_rect.x + 15, score_y, card_rect.width - 30, 50)
                        entry_surf = pygame.Surface((entry_rect.width, entry_rect.height), pygame.SRCALPHA)
                        entry_surf.fill((color[0], color[1], color[2], 30))
                        
                        entry_mask = pygame.Surface((entry_rect.width, entry_rect.height), pygame.SRCALPHA)
                        pygame.draw.rect(entry_mask, (255, 255, 255, 255), entry_mask.get_rect(), border_radius=10)
                        entry_surf.blit(entry_mask, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
                        
                        self.screen.blit(entry_surf, entry_rect)
                        pygame.draw.rect(self.screen, (*color, 100), entry_rect, 1, border_radius=10)
                        
                        # Draw medal icon (instead of emoji)
                        medal_x = entry_rect.x + 18
                        medal_y = score_y + 10
                        medal_col = medal_colors[i]
                        
                        pygame.draw.circle(self.screen, medal_col, (medal_x, medal_y), 12)
                        pygame.draw.circle(self.screen, (medal_col[0]//2, medal_col[1]//2, medal_col[2]//2), (medal_x, medal_y), 12, 2)
                        
                        # Rank number
                        rank_font = pygame.font.Font(None, 18)
                        rank_text = rank_font.render(str(i + 1), True, BLACK)
                        rank_rect = rank_text.get_rect(center=(medal_x, medal_y))
                        self.screen.blit(rank_text, rank_rect)
                        
                        # Name
                        display_name = name if len(name) <= 9 else name[:9] + "..."
                        name_text = score_font.render(display_name, True, TEXT_PRIMARY)
                        self.screen.blit(name_text, (entry_rect.x + 40, score_y + 5))
                        
                        # Score
                        score_text = score_font.render(str(score), True, ACCENT_YELLOW)
                        score_rect = score_text.get_rect(right=entry_rect.right - 10, y=score_y + 5)
                        self.screen.blit(score_text, score_rect)
                else:
                    no_score_font = pygame.font.Font(None, 20)
                    no_score_text = no_score_font.render("No scores yet", True, TEXT_TERTIARY)
                    no_score_rect = no_score_text.get_rect(center=(card_rect.centerx, card_rect.centery + 20))
                    self.screen.blit(no_score_text, no_score_rect)
            
            # Footer
            footer_font = pygame.font.Font(None, 22)
            footer = footer_font.render("Press ESC to return", True, TEXT_TERTIARY)
            footer_rect = footer.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 25))
            self.screen.blit(footer, footer_rect)
            
            pygame.display.flip()
            self.clock.tick(30)

    async def run(self):
        """Main game loop"""
        while self.running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
            
            if self.current_state == "menu":
                await self.run_menu()
            
            pygame.display.flip()
            self.clock.tick(FPS)
            await asyncio.sleep(0)
        
        pygame.quit()
        sys.exit()


async def main():
    """Main entry point"""
    platform = GamePlatform()
    await platform.run()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n✨ Thanks for playing!")
        pygame.quit()
        sys.exit()
