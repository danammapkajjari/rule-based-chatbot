"""
Centralized Structured Logging Module
"""

import logging
import sys


def setup_logger(name: str = "rulebot", level: int = logging.INFO) -> logging.Logger:
    """
    Configures and returns a structured logger for the application.
    """
    logger = logging.getLogger(name)
    
    # Avoid duplicate handlers if already configured
    if logger.hasHandlers():
        return logger
        
    logger.setLevel(level)
    
    # Stream Handler with formatted output
    handler = logging.StreamHandler(sys.stdout)
    handler.setLevel(level)
    
    formatter = logging.Formatter(
        fmt="%(asctime)s [%(levelname)s] [%(name)s:%(module)s]: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    handler.setFormatter(formatter)
    logger.addHandler(handler)
    
    return logger


def get_logger(name: str = "rulebot") -> logging.Logger:
    """Returns an existing logger or sets up a new one."""
    return logging.getLogger(name)
