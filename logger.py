"""Logging setup for the Hotel Booking Agency project."""

import logging
from pathlib import Path


LOG_FILE = Path(__file__).resolve().parent / "bookings.log"


def get_booking_logger() -> logging.Logger:
    """Create and return a logger that writes booking details to bookings.log."""
    logger = logging.getLogger("booking_logger")
    logger.setLevel(logging.INFO)

    # Avoid adding duplicate handlers when Flask reloads the application.
    if not logger.handlers:
        file_handler = logging.FileHandler(LOG_FILE)
        file_handler.setLevel(logging.INFO)

        formatter = logging.Formatter(
            "%(asctime)s\n%(message)s",
            datefmt="%Y-%m-%d %H:%M",
        )
        file_handler.setFormatter(formatter)

        logger.addHandler(file_handler)
        logger.propagate = False

    return logger
