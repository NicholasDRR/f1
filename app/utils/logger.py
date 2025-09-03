"""
Application logging utilities.
"""
import logging
import sys
from typing import Optional

from app.config import settings


def setup_logger(
    name: str,
    level: Optional[str] = None,
    format_string: Optional[str] = None
) -> logging.Logger:
    """
    Configure a custom logger.
    
    Args:
        name: Logger name
        level: Log level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        format_string: Custom format string
        
    Returns:
        logging.Logger: Configured logger
    """
    logger = logging.getLogger(name)
    
    if logger.handlers:
        return logger
    
    log_level = level or settings.log_level
    logger.setLevel(getattr(logging, log_level.upper()))
    
    if format_string is None:
        format_string = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    
    formatter = logging.Formatter(format_string)
    
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    logger.propagate = False
    
    return logger


def get_logger(name: str) -> logging.Logger:
    """
    Return a configured logger.
    
    Args:
        name: Logger name
        
    Returns:
        logging.Logger: Configured logger
    """
    return setup_logger(name)
