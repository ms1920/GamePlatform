"""Enhanced database handler with full CRUD operations"""
import sqlite3
from datetime import datetime

DB_PATH = "game_platform.db"

def connect():
    return sqlite3.connect(DB_PATH)

def setup():
    """Initialize database tables"""
    with connect() as conn:
        c = conn.cursor()
        c.execute(
            "CREATE TABLE IF NOT EXISTS players (id INTEGER PRIMARY KEY, name TEXT UNIQUE)"
        )
        # FIXED: Changed to 'scores' table with timestamp
        c.execute("""
            CREATE TABLE IF NOT EXISTS scores (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                player_id INTEGER NOT NULL,
                game TEXT NOT NULL,
                score INTEGER NOT NULL,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(player_id) REFERENCES players(id)
            )
        """)
        # Keep highscores for backward compatibility
        c.execute(
            "CREATE TABLE IF NOT EXISTS highscores (id INTEGER PRIMARY KEY, player_id INTEGER, game TEXT, score INTEGER, FOREIGN KEY(player_id) REFERENCES players(id))"
        )
        conn.commit()

# ============== EXISTING FUNCTIONS (FIXED) ==============

def register_player(name):
    """Register player and return player_id"""
    with connect() as conn:
        c = conn.cursor()
        c.execute("INSERT OR IGNORE INTO players (name) VALUES (?)", (name,))
        conn.commit()
        c.execute("SELECT id FROM players WHERE name=?", (name,))
        return c.fetchone()[0]

def save_score(player_id, game, score):
    """Save score for player (saves EVERY score, not just high scores)"""
    with connect() as conn:
        c = conn.cursor()
        
        # Save to scores table (for analytics - ALL scores)
        c.execute(
            "INSERT INTO scores (player_id, game, score, timestamp) VALUES (?, ?, ?, ?)",
            (player_id, game, score, datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
        )
        
        # Update highscores table (for leaderboard - BEST score only)
        c.execute("SELECT score FROM highscores WHERE player_id=? AND game=?", (player_id, game))
        result = c.fetchone()
        if result is None or score > result[0]:
            c.execute(
                "INSERT OR REPLACE INTO highscores (player_id, game, score) VALUES (?, ?, ?)",
                (player_id, game, score),
            )
        
        conn.commit()
        print(f"✅ Score saved: {score} for player {player_id} in {game}")

def get_high_score(player_id, game):
    """Get player's high score for specific game"""
    with connect() as conn:
        c = conn.cursor()
        c.execute("SELECT score FROM highscores WHERE player_id=? AND game=?", (player_id, game))
        result = c.fetchone()
        return result[0] if result else 0

def get_top_scores(game, top_n=3):
    """Get top N scores for a game (shows multiple entries per player if they have multiple top scores)"""
    with connect() as conn:
        c = conn.cursor()
        # FIXED: Get ALL top scores, not just one per player
        c.execute("""
            SELECT players.name, scores.score 
            FROM scores 
            JOIN players ON scores.player_id = players.id 
            WHERE scores.game=? 
            ORDER BY scores.score DESC 
            LIMIT ?
        """, (game, top_n))
        return c.fetchall()

# ============== NEW CRUD FUNCTIONS ==============

# ---------- CREATE ----------

def create_player(name):
    """Create a new player (alternative to register_player)"""
    try:
        with connect() as conn:
            c = conn.cursor()
            c.execute("INSERT INTO players (name) VALUES (?)", (name,))
            conn.commit()
            return c.lastrowid
    except sqlite3.IntegrityError:
        return None

def create_score(player_id, game, score):
    """Create a new score entry"""
    with connect() as conn:
        c = conn.cursor()
        c.execute(
            "INSERT INTO scores (player_id, game, score, timestamp) VALUES (?, ?, ?, ?)",
            (player_id, game, score, datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
        )
        conn.commit()
        return c.lastrowid

# ---------- READ ----------

def get_all_players():
    """Get all players"""
    with connect() as conn:
        c = conn.cursor()
        c.execute("SELECT id, name FROM players ORDER BY name")
        return c.fetchall()

def get_player_by_id(player_id):
    """Get player by ID"""
    with connect() as conn:
        c = conn.cursor()
        c.execute("SELECT id, name FROM players WHERE id=?", (player_id,))
        return c.fetchone()

def get_player_by_name(name):
    """Get player by name"""
    with connect() as conn:
        c = conn.cursor()
        c.execute("SELECT id, name FROM players WHERE name=?", (name,))
        return c.fetchone()

def get_all_scores():
    """Get all scores with player names"""
    with connect() as conn:
        c = conn.cursor()
        c.execute("""
            SELECT scores.id, players.name, scores.game, scores.score, scores.timestamp
            FROM scores 
            JOIN players ON scores.player_id = players.id 
            ORDER BY scores.timestamp DESC
        """)
        return c.fetchall()

def get_player_scores(player_id):
    """Get all scores for a specific player"""
    with connect() as conn:
        c = conn.cursor()
        c.execute(
            "SELECT game, score, timestamp FROM scores WHERE player_id=? ORDER BY timestamp DESC",
            (player_id,)
        )
        return c.fetchall()

def get_scores_by_game(game):
    """Get all scores for a specific game"""
    with connect() as conn:
        c = conn.cursor()
        c.execute("""
            SELECT players.name, scores.score, scores.timestamp
            FROM scores 
            JOIN players ON scores.player_id = players.id 
            WHERE scores.game=? 
            ORDER BY scores.score DESC
        """, (game,))
        return c.fetchall()

def search_players(search_term):
    """Search players by name (partial match)"""
    with connect() as conn:
        c = conn.cursor()
        c.execute(
            "SELECT id, name FROM players WHERE name LIKE ? ORDER BY name",
            (f"%{search_term}%",)
        )
        return c.fetchall()

# ---------- UPDATE ----------

def update_player_name(player_id, new_name):
    """Update player's name"""
    try:
        with connect() as conn:
            c = conn.cursor()
            c.execute("UPDATE players SET name=? WHERE id=?", (new_name, player_id))
            conn.commit()
            return c.rowcount > 0
    except sqlite3.IntegrityError:
        return False

def update_score(score_id, new_score):
    """Update a specific score entry"""
    with connect() as conn:
        c = conn.cursor()
        c.execute("UPDATE scores SET score=? WHERE id=?", (new_score, score_id))
        conn.commit()
        return c.rowcount > 0

def update_player_high_score(player_id, game, new_score):
    """Update or insert player's high score for a game"""
    with connect() as conn:
        c = conn.cursor()
        c.execute("""
            INSERT OR REPLACE INTO highscores (player_id, game, score) 
            VALUES (?, ?, ?)
        """, (player_id, game, new_score))
        conn.commit()
        return True

# ---------- DELETE ----------

def delete_player(player_id):
    """Delete a player and all their scores"""
    with connect() as conn:
        c = conn.cursor()
        c.execute("DELETE FROM scores WHERE player_id=?", (player_id,))
        c.execute("DELETE FROM highscores WHERE player_id=?", (player_id,))
        c.execute("DELETE FROM players WHERE id=?", (player_id,))
        conn.commit()
        return c.rowcount > 0

def delete_score(id):
    """Delete a specific score entry"""
    with connect() as conn:
        c = conn.cursor()
        c.execute("DELETE FROM highscores WHERE id=?", (id,))
        conn.commit()
        return c.rowcount > 0

def delete_player_scores(player_id, game=None):
    """Delete all scores for a player (optionally for a specific game)"""
    with connect() as conn:
        c = conn.cursor()
        if game:
            c.execute("DELETE FROM scores WHERE player_id=? AND game=?", (player_id, game))
        else:
            c.execute("DELETE FROM scores WHERE player_id=?", (player_id,))
        conn.commit()
        return c.rowcount

def delete_all_scores():
    """Delete all scores (keep players)"""
    with connect() as conn:
        c = conn.cursor()
        c.execute("DELETE FROM scores")
        c.execute("DELETE FROM highscores")
        conn.commit()
        return c.rowcount

def delete_all_data():
    """Delete all players and scores (DANGER!)"""
    with connect() as conn:
        c = conn.cursor()
        c.execute("DELETE FROM scores")
        c.execute("DELETE FROM highscores")
        c.execute("DELETE FROM players")
        conn.commit()
        return True

# ---------- STATISTICS ----------

def get_player_count():
    """Get total number of players"""
    with connect() as conn:
        c = conn.cursor()
        c.execute("SELECT COUNT(*) FROM players")
        return c.fetchone()[0]

def get_total_games_played():
    """Get total number of games played"""
    with connect() as conn:
        c = conn.cursor()
        c.execute("SELECT COUNT(*) FROM scores")
        return c.fetchone()[0]

def get_top_player():
    """Get player with highest total score across all games"""
    with connect() as conn:
        c = conn.cursor()
        c.execute("""
            SELECT players.name, SUM(scores.score) as total 
            FROM scores 
            JOIN players ON scores.player_id = players.id 
            GROUP BY players.name 
            ORDER BY total DESC 
            LIMIT 1
        """)
        return c.fetchone()

def get_game_statistics(game):
    """Get statistics for a specific game"""
    with connect() as conn:
        c = conn.cursor()
        c.execute("""
            SELECT 
                COUNT(*) as total_plays,
                AVG(score) as avg_score,
                MAX(score) as max_score,
                MIN(score) as min_score
            FROM scores 
            WHERE game=?
        """, (game,))
        return c.fetchone()
