"""
Logging configuration for the podcast analysis system.
"""

import logging
import sys
from typing import Optional


def setup_logger(
    name: str = "podcast_agent",
    level: str = "INFO",
    format_string: Optional[str] = None
) -> logging.Logger:
    """
    Configure and return a logger instance.

    Also configures the root logger so all child loggers inherit the level.

    Args:
        name: Logger name
        level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        format_string: Custom format string (optional)

    Returns:
        Configured logger instance
    """
    # Set level for root logger so all child loggers inherit it
    log_level = getattr(logging, level.upper(), logging.INFO)
    logging.root.setLevel(log_level)

    # Configure root logger with handler if not already configured
    if not logging.root.handlers:
        root_handler = logging.StreamHandler(sys.stdout)
        root_handler.setLevel(log_level)
        if format_string is None:
            format_string = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        root_formatter = logging.Formatter(format_string)
        root_handler.setFormatter(root_formatter)
        logging.root.addHandler(root_handler)
    else:
        # Update existing handler levels
        for handler in logging.root.handlers:
            handler.setLevel(log_level)

    # Get named logger - it will propagate to root logger (no dedicated handler needed)
    logger = logging.getLogger(name)
    logger.setLevel(log_level)

    return logger


# Default logger instance
logger = setup_logger()
