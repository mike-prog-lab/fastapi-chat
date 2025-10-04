# app/core/logging.py
"""
Simple logging setup with loguru.

✅ ONE function to initialize
✅ NO factory, NO containers, NO complexity
"""

import sys

from loguru import logger


def setup_logging(
    level: str = "INFO", log_file: str | None = None, log_format: str = "json"
):
    """
    Setup loguru logging.

    Call this ONCE at application startup.
    """

    # Remove default handler
    logger.remove()

    # Console handler
    if log_format == "json":
        logger.add(
            sys.stdout,
            level=level,
            serialize=True,  # ✅ JSON output
        )
    else:
        logger.add(
            sys.stdout,
            level=level,
            format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> | <level>{message}</level>",
        )

    # File handler
    if log_file:
        logger.add(
            log_file,
            level=level,
            rotation="10 MB",
            retention="7 days",
            compression="zip",
            serialize=(log_format == "json"),
        )

    return logger
