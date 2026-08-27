"""
Application Configuration Module
Handles configuration loading for Development, Testing, and Production environments.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Base project directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Load .env file
load_dotenv(BASE_DIR / '.env')


class BaseConfig:
    """Base configuration with shared defaults."""
    SECRET_KEY = os.getenv('SECRET_KEY', 'rulebot-default-secret-key-replace-in-prod')
    DEBUG = False
    TESTING = False
    
    # Server settings
    PORT = int(os.getenv('PORT', 5000))
    HOST = os.getenv('HOST', '127.0.0.1')
    
    # CORS settings
    CORS_ORIGINS = os.getenv('CORS_ORIGINS', '*')
    
    # Rule engine and typing delay
    RULE_CONFIDENCE_THRESHOLD = float(os.getenv('RULE_CONFIDENCE_THRESHOLD', 0.6))
    SIMULATE_TYPING_DELAY = float(os.getenv('SIMULATE_TYPING_DELAY', 0.4))
    
    # Gemini AI hybrid settings
    GEMINI_API_KEY = os.getenv('GEMINI_API_KEY', '').strip()
    GEMINI_MODEL = os.getenv('GEMINI_MODEL', 'gemini-1.5-flash').strip()
    
    # Data paths
    DATA_DIR = BASE_DIR / 'app' / 'data'
    RULES_FILE = DATA_DIR / 'rules.json'
    FALLBACKS_FILE = DATA_DIR / 'fallbacks.json'


class DevelopmentConfig(BaseConfig):
    """Development environment configuration."""
    DEBUG = True
    FLASK_ENV = 'development'


class TestingConfig(BaseConfig):
    """Testing environment configuration."""
    TESTING = True
    DEBUG = True
    SIMULATE_TYPING_DELAY = 0.0  # Zero delay for rapid tests
    GEMINI_API_KEY = ''  # Ensure purely local deterministic tests


class ProductionConfig(BaseConfig):
    """Production environment configuration."""
    DEBUG = False
    FLASK_ENV = 'production'
    SIMULATE_TYPING_DELAY = 0.2


# Configuration dictionary lookup
CONFIG_MAP = {
    'development': DevelopmentConfig,
    'testing': TestingConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}


def get_config(env_name=None):
    """Return appropriate configuration class based on environment name."""
    if not env_name:
        env_name = os.getenv('FLASK_ENV', 'development').lower()
    return CONFIG_MAP.get(env_name, DevelopmentConfig)
