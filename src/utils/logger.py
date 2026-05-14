"""Logging configuration using loguru"""

import sys
from pathlib import Path
from loguru import logger


def setup_logger(config: dict):
    """
    Setup loguru logger with configuration.

    Args:
        config: Logging configuration dict with keys:
            - level: Log level (DEBUG, INFO, WARNING, ERROR)
            - format: Log format string
            - output: Log file path
            - rotation: Log rotation size
            - console_output: Whether to output to console
    """
    # Remove default handler
    logger.remove()

    # Get configuration
    level = config.get('level', 'INFO')
    log_format = config.get('format', "{time} | {level} | {message}")
    output_file = config.get('output', 'logs/pipeline.log')
    rotation = config.get('rotation', '100 MB')
    console_output = config.get('console_output', True)

    # Add console handler if enabled
    if console_output:
        logger.add(
            sys.stderr,
            format=log_format,
            level=level,
            colorize=True
        )

    # Add file handler
    if output_file:
        output_path = Path(output_file)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        logger.add(
            str(output_path),
            format=log_format,
            level=level,
            rotation=rotation,
            compression="zip",
            retention="30 days"
        )

    logger.info(f"Logger initialized: level={level}, output={output_file}")


def get_logger():
    """Get configured logger instance"""
    return logger
