"""
Logging Configuration for iDoctor Pro 2.0
=========================================
Centralized logging setup with file rotation and console output
"""

import logging
from logging.handlers import RotatingFileHandler
import sys
from pathlib import Path

def setup_logging(log_level=logging.INFO, log_file="idoctor.log"):
    """
    Configure application-wide logging
    
    Args:
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_file: Path to log file
    """
    # Create logger
    logger = logging.getLogger()
    logger.setLevel(logging.DEBUG)  # Capture all levels
    
    # Clear any existing handlers
    logger.handlers.clear()
    
    # File handler with rotation (10 MB max, 5 backups)
    file_handler = RotatingFileHandler(
        log_file,
        maxBytes=10*1024*1024,  # 10 MB
        backupCount=5,
        encoding='utf-8'
    )
    file_handler.setLevel(logging.DEBUG)  # Log everything to file
    
    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(log_level)  # User-configured level
    
    # Formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    file_handler.setFormatter(formatter)
    console_handler.setFormatter(formatter)
    
    # Add handlers to logger
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    
    # Log startup
    logger.info("="*60)
    logger.info("iDoctor Pro 2.0 - Logging initialized")
    logger.info(f"Log file: {Path(log_file).absolute()}")
    logger.info(f"Log level (console): {logging.getLevelName(log_level)}")
    logger.info("="*60)
    
    return logger


def get_logger(name):
    """
    Get a logger instance for a specific module
    
    Args:
        name: Usually __name__ from the calling module
        
    Returns:
        Logger instance
    """
    return logging.getLogger(name)
