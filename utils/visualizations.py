"""
Visualizations Module - Matplotlib-powered charts and graphs
"""
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend for pygame
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.figure import Figure
import numpy as np
import io
import pygame
from datetime import datetime, timedelta
from utils.analytics import GameAnalytics

class ChartGenerator:
    """Generate charts for display in pygame"""
    
    def __init__(self):
        self.analytics = GameAnalytics()
        # Dark theme for charts
        plt.style.use('dark_background')
        
    def fig_to_surface(self, fig):
        """Convert matplotlib figure to pygame surface"""
        buf = io.BytesIO()
        fig.savefig(buf, format='png', dpi=100, bbox_inches='tight', facecolor='#0a0a0f')
        buf.seek(0)
        img = pygame.image.load(buf)
        buf.close()
        plt.close(fig)
        return img
    
    def create_score_history_chart(self, player_id, width=800, height=400):
        """Line chart of score history"""
        df = self.analytics.get_player_stats_df(player_id)
        
        if df.empty:
            return self._create_no_data_chart(width, height)
        
        fig, ax = plt.subplots(figsize=(width/100, height/100))
        
        # Sort by timestamp
        df = df.sort_values('timestamp')
        
        # Plot each game type separately
        games = df['game'].unique()
        colors = ['#0a84ff', '#ff375f', '#32d74b', '#ffd60a', '#bf5af2', '#ff9f0a']
        
        for i, game in enumerate(games):
            game_df = df[df['game'] == game]
            ax.plot(game_df['timestamp'], game_df['score'], 
                   marker='o', label=game.upper(), 
                   color=colors[i % len(colors)], linewidth=2, markersize=6)
        
        ax.set_xlabel('Date', fontsize=12, color='#ffffff')
        ax.set_ylabel('Score', fontsize=12, color='#ffffff')
        ax.set_title('Score History Over Time', fontsize=16, fontweight='bold', color='#ffffff', pad=20)
        ax.legend(loc='upper left', framealpha=0.9)
        ax.grid(True, alpha=0.2, linestyle='--')
        
        # Rotate date labels
        plt.xticks(rotation=45, ha='right')
        
        fig.tight_layout()
        return self.fig_to_surface(fig)
    
    def create_game_distribution_chart(self, player_id, width=600, height=400):
        """Pie chart of games played"""
        df = self.analytics.get_player_stats_df(player_id)
        
        if df.empty:
            return self._create_no_data_chart(width, height)
        
        fig, ax = plt.subplots(figsize=(width/100, height/100))
        
        game_counts = df['game'].value_counts()
        colors = ['#0a84ff', '#ff375f', '#32d74b', '#ffd60a', '#bf5af2', '#ff9f0a']
        
        # Create exploded effect for largest slice
        explode = [0.1 if i == 0 else 0 for i in range(len(game_counts))]
        
        wedges, texts, autotexts = ax.pie(
            game_counts.values,
            labels=[g.upper() for g in game_counts.index],
            autopct='%1.1f%%',
            colors=colors[:len(game_counts)],
            explode=explode,
            shadow=True,
            startangle=90,
            textprops={'fontsize': 11, 'weight': 'bold'}
        )
        
        # Make percentage text white
        for autotext in autotexts:
            autotext.set_color('white')
        
        ax.set_title('Games Played Distribution', fontsize=16, fontweight='bold', color='#ffffff', pad=20)
        
        fig.tight_layout()
        return self.fig_to_surface(fig)
    
    def create_performance_comparison_chart(self, player_id, width=800, height=400):
        """Bar chart comparing performance across games"""
        df = self.analytics.get_player_stats_df(player_id)
        
        if df.empty:
            return self._create_no_data_chart(width, height)
        
        fig, ax = plt.subplots(figsize=(width/100, height/100))
        
        # Calculate stats per game
        game_stats = df.groupby('game')['score'].agg(['mean', 'max', 'count'])
        game_stats = game_stats.sort_values('mean', ascending=False)
        
        x = np.arange(len(game_stats))
        width_bar = 0.35
        
        bars1 = ax.bar(x - width_bar/2, game_stats['mean'], width_bar, 
                      label='Average Score', color='#0a84ff', alpha=0.8)
        bars2 = ax.bar(x + width_bar/2, game_stats['max'], width_bar, 
                      label='High Score', color='#32d74b', alpha=0.8)
        
        ax.set_xlabel('Game', fontsize=12, color='#ffffff')
        ax.set_ylabel('Score', fontsize=12, color='#ffffff')
        ax.set_title('Performance by Game', fontsize=16, fontweight='bold', color='#ffffff', pad=20)
        ax.set_xticks(x)
        ax.set_xticklabels([g.upper() for g in game_stats.index], rotation=45, ha='right')
        ax.legend(framealpha=0.9)
        ax.grid(True, alpha=0.2, axis='y', linestyle='--')
        
        # Add value labels on bars
        for bars in [bars1, bars2]:
            for bar in bars:
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height,
                       f'{int(height)}',
                       ha='center', va='bottom', fontsize=9, color='#ffffff')
        
        fig.tight_layout()
        return self.fig_to_surface(fig)
    
    def create_weekly_activity_chart(self, player_id, width=800, height=400):
        """Activity heatmap for last 7 days"""
        df = self.analytics.get_player_stats_df(player_id)
        
        if df.empty:
            return self._create_no_data_chart(width, height)
        
        fig, ax = plt.subplots(figsize=(width/100, height/100))
        
        # Get last 7 days
        end_date = datetime.now()
        start_date = end_date - timedelta(days=6)
        
        # Create date range
        date_range = [start_date + timedelta(days=i) for i in range(7)]
        day_names = [d.strftime('%A') for d in date_range]
        
        # Count games per day
        daily_counts = []
        for date in date_range:
            count = len(df[(df['timestamp'].dt.date == date.date())])
            daily_counts.append(count)
        
        colors_gradient = ['#1a1a2e' if c == 0 else 
                          '#0a84ff' if c <= 2 else 
                          '#32d74b' if c <= 5 else 
                          '#ffd60a' for c in daily_counts]
        
        bars = ax.bar(day_names, daily_counts, color=colors_gradient, alpha=0.9)
        
        ax.set_xlabel('Day', fontsize=12, color='#ffffff')
        ax.set_ylabel('Games Played', fontsize=12, color='#ffffff')
        ax.set_title('Weekly Activity', fontsize=16, fontweight='bold', color='#ffffff', pad=20)
        ax.grid(True, alpha=0.2, axis='y', linestyle='--')
        
        # Add value labels
        for bar, count in zip(bars, daily_counts):
            if count > 0:
                ax.text(bar.get_x() + bar.get_width()/2., bar.get_height(),
                       str(count), ha='center', va='bottom', fontsize=10, color='#ffffff')
        
        plt.xticks(rotation=45, ha='right')
        fig.tight_layout()
        return self.fig_to_surface(fig)
    
    def create_progress_chart(self, player_id, game, width=800, height=400):
        """Show improvement trend for specific game"""
        df = self.analytics.get_player_stats_df(player_id)
        df = df[df['game'] == game].sort_values('timestamp')
        
        if df.empty or len(df) < 2:
            return self._create_no_data_chart(width, height)
        
        fig, ax = plt.subplots(figsize=(width/100, height/100))
        
        # Plot scores
        ax.plot(df['timestamp'], df['score'], 
               marker='o', color='#0a84ff', linewidth=2, markersize=8, label='Score')
        
        # Add trend line
        x_numeric = np.arange(len(df))
        z = np.polyfit(x_numeric, df['score'], 1)
        p = np.poly1d(z)
        ax.plot(df['timestamp'], p(x_numeric), 
               "--", color='#32d74b', linewidth=2, alpha=0.8, label='Trend')
        
        # Fill area under score line
        ax.fill_between(df['timestamp'], df['score'], alpha=0.3, color='#0a84ff')
        
        ax.set_xlabel('Date', fontsize=12, color='#ffffff')
        ax.set_ylabel('Score', fontsize=12, color='#ffffff')
        ax.set_title(f'{game.upper()} - Progress Over Time', 
                    fontsize=16, fontweight='bold', color='#ffffff', pad=20)
        ax.legend(framealpha=0.9)
        ax.grid(True, alpha=0.2, linestyle='--')
        
        plt.xticks(rotation=45, ha='right')
        fig.tight_layout()
        return self.fig_to_surface(fig)
    
    def create_leaderboard_chart(self, game, width=800, height=500):
        """Top 10 leaderboard visualization"""
        df = self.analytics.get_leaderboard_df(game, limit=10)
        
        if df.empty:
            return self._create_no_data_chart(width, height)
        
        fig, ax = plt.subplots(figsize=(width/100, height/100))
        
        # Create horizontal bar chart
        colors = ['#ffd60a' if i == 0 else '#c0c0c0' if i == 1 else '#cd7f32' if i == 2 else '#0a84ff' 
                 for i in range(len(df))]
        
        bars = ax.barh(df['name'], df['score'], color=colors, alpha=0.9)
        
        ax.set_xlabel('Score', fontsize=12, color='#ffffff')
        ax.set_ylabel('Player', fontsize=12, color='#ffffff')
        ax.set_title(f'{game.upper()} - Top 10 Leaderboard', 
                    fontsize=16, fontweight='bold', color='#ffffff', pad=20)
        ax.grid(True, alpha=0.2, axis='x', linestyle='--')
        
        # Add rank medals
        medals = ['🥇', '🥈', '🥉']
        for i, (bar, score) in enumerate(zip(bars, df['score'])):
            # Add score value
            ax.text(bar.get_width(), bar.get_y() + bar.get_height()/2,
                   f' {int(score)}', va='center', fontsize=11, color='#ffffff', fontweight='bold')
            # Add medal for top 3
            if i < 3:
                ax.text(-max(df['score'])*0.05, bar.get_y() + bar.get_height()/2,
                       medals[i], va='center', ha='right', fontsize=14)
        
        fig.tight_layout()
        return self.fig_to_surface(fig)
    
    def create_achievements_chart(self, player_id, width=600, height=400):
        """Achievement progress visualization"""
        achievements = self.analytics.get_achievement_progress(player_id)
        
        fig, ax = plt.subplots(figsize=(width/100, height/100))
        
        # Achievement data
        achievement_names = list(achievements.keys())
        achievement_status = [1 if v else 0 for v in achievements.values()]
        
        colors = ['#32d74b' if status else '#ff375f' for status in achievement_status]
        
        bars = ax.barh(achievement_names, achievement_status, color=colors, alpha=0.9)
        
        ax.set_xlim(0, 1)
        ax.set_xlabel('Status', fontsize=12, color='#ffffff')
        ax.set_title('Achievement Progress', fontsize=16, fontweight='bold', color='#ffffff', pad=20)
        ax.set_xticks([0, 1])
        ax.set_xticklabels(['Locked', 'Unlocked'])
        ax.grid(True, alpha=0.2, axis='x', linestyle='--')
        
        # Add checkmark/cross
        for bar, status in zip(bars, achievement_status):
            symbol = '✓' if status else '✗'
            color = '#32d74b' if status else '#ff375f'
            ax.text(0.5, bar.get_y() + bar.get_height()/2,
                   symbol, va='center', ha='center', fontsize=16, color=color, fontweight='bold')
        
        fig.tight_layout()
        return self.fig_to_surface(fig)
    
    def _create_no_data_chart(self, width, height):
        """Create placeholder chart when no data available"""
        fig, ax = plt.subplots(figsize=(width/100, height/100))
        ax.text(0.5, 0.5, 'No Data Available\nPlay some games first!', 
               ha='center', va='center', fontsize=20, color='#666666',
               transform=ax.transAxes)
        ax.axis('off')
        fig.tight_layout()
        return self.fig_to_surface(fig)
    
    def close(self):
        """Clean up"""
        self.analytics.close()
