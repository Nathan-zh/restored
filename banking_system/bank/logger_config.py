"""Logging setup for the banking system CLI application."""

from __future__ import annotations

import logging
from pathlib import Path


def setup_logging(log_dir: Path) -> logging.Logger:
    """Configure console and file logging.

    Console handler prints INFO and above for user-facing feedback.
    File handler stores WARNING and above under logs/banking.log.
    """
    log_dir.mkdir(parents=True, exist_ok=True)
    log_file = log_dir / "banking.log"

    logger = logging.getLogger("banking_system")
    logger.setLevel(logging.INFO)

    if logger.handlers:
        return logger

    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_formatter = logging.Formatter("%(levelname)s: %(message)s")
    console_handler.setFormatter(console_formatter)

    file_handler = logging.FileHandler(log_file)
    file_handler.setLevel(logging.WARNING)
    file_formatter = logging.Formatter(
        "%(asctime)s | %(name)s | %(levelname)s | %(message)s"
    )
    file_handler.setFormatter(file_formatter)

    logger.addHandler(console_handler)
    logger.addHandler(file_handler)
    return logger
