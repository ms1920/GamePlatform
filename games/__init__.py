"""
Game modules for the gaming platform 

This package contains all individual game implementations.
Each game is designed to run both natively and in web browsers.
"""

# Import all game runners
from games.snake import run_snake
from games.pong import run_pong
from games.space_shooter import run_space_shooter
from games.breakout import run_breakout
from games.tetris import run_tetris
from games.flappy import run_flappy

# Package metadata
__version__ = '2.0.0'
__author__ = 'Python Gaming Platform'

# Available games
AVAILABLE_GAMES = {
    'snake': {
        'name': '🐍 Snake Game',
        'description': 'Classic snake game with obstacles and multiple levels',
        'controls': 'Arrow keys to move, R to restart',
        'runner': run_snake
    },
    'pong': {
        'name': '🏓 Pong',
        'description': 'Two-player paddle game with power effects',
        'controls': 'W/S for left, Arrow keys for right',
        'runner': run_pong
    },
    'space_shooter': {
        'name': '🚀 Space Shooter',
        'description': 'Fast-paced shooting action with power-ups',
        'controls': 'Arrow keys to move, Space to shoot',
        'runner': run_space_shooter
    },
    'breakout': {
        'name': '🧱 Breakout',
        'description': 'Break all the bricks across multiple levels',
        'controls': 'Arrow keys to move paddle, Space to launch',
        'runner': run_breakout
    },
    'tetris': {
        'name': '🟦 Tetris',
        'description': 'Classic block stacking puzzle game',
        'controls': 'Arrow keys to move, Space/Up to rotate',
        'runner': run_tetris
    },
    'flappy': {
        'name': '🐦 Flappy Bird',
        'description': 'Navigate through pipes by flapping',
        'controls': 'Space or Up arrow to flap',
        'runner': run_flappy
    }
}

# Make game runners available at package level
__all__ = [
    'run_snake',
    'run_pong',
    'run_space_shooter',
    'run_breakout',
    'run_tetris',
    'run_flappy',
    'AVAILABLE_GAMES'
]

def get_game_info(game_id):
    """
    Get information about a specific game
    
    Args:
        game_id (str): The game identifier
        
    Returns:
        dict: Game information or None if not found
    """
    return AVAILABLE_GAMES.get(game_id)

def list_all_games():
    """
    Get a list of all available games
    
    Returns:
        list: List of game IDs
    """
    return list(AVAILABLE_GAMES.keys())
