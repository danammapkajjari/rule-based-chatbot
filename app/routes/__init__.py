"""
Routes package registering main and chat blueprints.
"""

from .main_routes import main_bp
from .chat_routes import chat_bp

__all__ = ['main_bp', 'chat_bp']
