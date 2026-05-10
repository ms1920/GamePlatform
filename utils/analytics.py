"""
Analytics Module - Pandas-powered game statistics and analysis
"""
import pandas as pd
import sqlite3
from datetime import datetime, timedelta

class GameAnalytics:
    """Advanced analytics using Pandas"""
    
    def __init__(self):
        self.conn = sqlite3.connect('game_platform.db')
        self._ensure_tables_exist()
    
    def _ensure_tables_exist(self):
        """Check if required tables exist, create if not"""
        cursor = self.conn.cursor()
        
        # Check if scores table exists
        cursor.execute("""
            SELECT name FROM sqlite_master 
            WHERE type='table' AND name='scores'
        """)
        
        if not cursor.fetchone():
            # Create scores table if it doesn't exist
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS scores (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    player_id INTEGER NOT NULL,
                    game TEXT NOT NULL,
                    score INTEGER NOT NULL,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (player_id) REFERENCES players(id)
                )
            """)
            self.conn.commit()
            print("✅ Created scores table")
        
    def get_player_stats_df(self, player_id):
        """Get player stats as DataFrame"""
        try:
            query = """
                SELECT game, score, timestamp 
                FROM scores 
                WHERE player_id = ?
                ORDER BY timestamp DESC
            """
            df = pd.read_sql_query(query, self.conn, params=(player_id,))
            if not df.empty:
                df['timestamp'] = pd.to_datetime(df['timestamp'])
            return df
        except Exception as e:
            print(f"⚠️  Error getting player stats: {e}")
            return pd.DataFrame(columns=['game', 'score', 'timestamp'])
    
    def get_all_scores_df(self):
        """Get all scores as DataFrame"""
        try:
            query = """
                SELECT s.game, s.score, s.timestamp, p.name as player_name
                FROM scores s
                JOIN players p ON s.player_id = p.id
                ORDER BY s.timestamp DESC
            """
            df = pd.read_sql_query(query, self.conn)
            if not df.empty:
                df['timestamp'] = pd.to_datetime(df['timestamp'])
            return df
        except Exception as e:
            print(f"⚠️  Error getting all scores: {e}")
            return pd.DataFrame(columns=['game', 'score', 'timestamp', 'player_name'])
    
    def get_player_performance_summary(self, player_id):
        """Comprehensive player performance analysis"""
        df = self.get_player_stats_df(player_id)
        
        if df.empty:
            return None
        
        summary = {
            'total_games': len(df),
            'games_by_type': df['game'].value_counts().to_dict(),
            'average_score': df['score'].mean(),
            'highest_score': df['score'].max(),
            'lowest_score': df['score'].min(),
            'total_score': df['score'].sum(),
            'recent_trend': self._calculate_trend(df, days=7),
            'best_game': df.loc[df['score'].idxmax()]['game'],
            'most_played': df['game'].mode()[0] if not df['game'].mode().empty else None
        }
        
        return summary
    
    def _calculate_trend(self, df, days=7):
        """Calculate score trend over last N days"""
        if len(df) < 2:
            return "insufficient_data"
        
        cutoff = datetime.now() - timedelta(days=days)
        recent = df[df['timestamp'] >= cutoff]
        
        if len(recent) < 2:
            return "insufficient_data"
        
        recent = recent.sort_values('timestamp')
        recent['days_ago'] = (datetime.now() - recent['timestamp']).dt.days
        
        correlation = recent['days_ago'].corr(recent['score'])
        
        if correlation < -0.3:
            return "improving"
        elif correlation > 0.3:
            return "declining"
        else:
            return "stable"
    
    def get_leaderboard_df(self, game, limit=10):
        """Get leaderboard as DataFrame"""
        try:
            query = """
                SELECT p.name, s.score, s.timestamp
                FROM scores s
                JOIN players p ON s.player_id = p.id
                WHERE s.game = ?
                ORDER BY s.score DESC
                LIMIT ?
            """
            df = pd.read_sql_query(query, self.conn, params=(game, limit))
            if not df.empty:
                df['rank'] = range(1, len(df) + 1)
                df['timestamp'] = pd.to_datetime(df['timestamp'])
            return df
        except Exception as e:
            print(f"⚠️  Error getting leaderboard: {e}")
            return pd.DataFrame(columns=['name', 'score', 'timestamp', 'rank'])
    
    def get_game_statistics(self, game):
        """Get detailed statistics for a specific game"""
        try:
            query = """
                SELECT score, timestamp
                FROM scores
                WHERE game = ?
            """
            df = pd.read_sql_query(query, self.conn, params=(game,))
            
            if df.empty:
                return None
            
            df['timestamp'] = pd.to_datetime(df['timestamp'])
            
            stats = {
                'total_plays': len(df),
                'average_score': df['score'].mean(),
                'median_score': df['score'].median(),
                'std_deviation': df['score'].std(),
                'min_score': df['score'].min(),
                'max_score': df['score'].max(),
                'quartiles': {
                    '25%': df['score'].quantile(0.25),
                    '50%': df['score'].quantile(0.50),
                    '75%': df['score'].quantile(0.75)
                },
                'recent_plays': len(df[df['timestamp'] >= datetime.now() - timedelta(days=7)]),
                'score_distribution': df['score'].value_counts().head(10).to_dict()
            }
            
            return stats
        except Exception as e:
            print(f"⚠️  Error getting game statistics: {e}")
            return None
    
    def get_achievement_progress(self, player_id):
        """Calculate achievement progress"""
        df = self.get_player_stats_df(player_id)
        
        achievements = {
            'novice': len(df) >= 1,
            'enthusiast': len(df) >= 10,
            'veteran': len(df) >= 50,
            'master': len(df) >= 100,
            'high_scorer': (df['score'] > 100).any() if not df.empty else False,
            'perfectionist': (df['score'] > 500).any() if not df.empty else False,
            'multi_game_player': df['game'].nunique() >= 3 if not df.empty else False,
            'weekly_warrior': len(df[df['timestamp'] >= datetime.now() - timedelta(days=7)]) >= 7 if not df.empty else False
        }
        
        return achievements
    
    def export_player_data(self, player_id, filename='player_data.csv'):
        """Export player data to CSV"""
        df = self.get_player_stats_df(player_id)
        if not df.empty:
            df.to_csv(filename, index=False)
            return filename
        return None
    
    def export_all_data(self, filename='all_game_data.csv'):
        """Export all game data to CSV"""
        df = self.get_all_scores_df()
        if not df.empty:
            df.to_csv(filename, index=False)
            return filename
        return None
    
    def close(self):
        """Close database connection"""
        self.conn.close()
