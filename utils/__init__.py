"""Utility modules for the gaming platform"""
from utils.colors import *
from utils.menu import Menu, Button
from utils import db

__version__ = '2.0.0'
__author__ = 'Python Gaming Platform'

__all__ = [
    'BLACK', 'WHITE', 'RED', 'GREEN', 'BLUE', 'YELLOW', 'CYAN', 'MAGENTA',
    'DARK_GRAY', 'GRAY', 'LIGHT_GRAY', 'NEON_BLUE', 'NEON_GREEN', 'NEON_PINK',
    'SNAKE_GREEN', 'FOOD_RED', 'PADDLE_BLUE', 'BALL_WHITE',
    'BRICK_ORANGE', 'BRICK_PURPLE', 'ENEMY_RED', 'PLAYER_CYAN',
    'BG_DARK', 'BG_SPACE', 'BG_MENU',
    'Menu', 'Button', 'db'
]
