"""
Shared utilities for the ML module.

Provides TMDB image URL helpers and other common functions.
"""

import os
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".env"))

TMDB_IMAGE_BASE = "https://image.tmdb.org/t/p/w500"
TMDB_API_KEY = os.getenv("TMDB_API_KEY", "")


def get_poster_url(poster_path: str) -> str:
    """
    Convert a TMDB poster path to a full image URL.

    Args:
        poster_path: The TMDB poster path (e.g., '/abc123.jpg').

    Returns:
        Full TMDB image URL, or empty string if no path provided.
    """
    if not poster_path:
        return ""
    return f"{TMDB_IMAGE_BASE}{poster_path}"
