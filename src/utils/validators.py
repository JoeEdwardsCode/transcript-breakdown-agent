"""
Validation utilities for input and output data.
"""

from pathlib import Path
from typing import Dict, Any, List
import json


def validate_transcript_file(file_path: str) -> bool:
    """
    Validate that a transcript file exists and is valid JSON.

    Args:
        file_path: Path to transcript JSON file

    Returns:
        True if valid, raises exception otherwise
    """
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"Transcript file not found: {file_path}")

    if not path.suffix == ".json":
        raise ValueError(f"Transcript file must be JSON: {file_path}")

    try:
        with open(path, 'r') as f:
            data = json.load(f)

        # Check required fields
        required_fields = ["episode_id", "title", "host", "transcript"]
        missing = [f for f in required_fields if f not in data]

        if missing:
            raise ValueError(f"Missing required fields: {', '.join(missing)}")

        # Validate transcript is a list
        if not isinstance(data["transcript"], list):
            raise ValueError("Transcript must be a list of segments")

        if len(data["transcript"]) == 0:
            raise ValueError("Transcript cannot be empty")

        return True

    except json.JSONDecodeError as e:
        raise ValueError(f"Invalid JSON in transcript file: {e}")


def validate_summary_word_count(summary: str, min_words: int = 200, max_words: int = 300) -> bool:
    """
    Validate that a summary meets word count requirements.

    Args:
        summary: Summary text
        min_words: Minimum word count
        max_words: Maximum word count

    Returns:
        True if valid, raises exception otherwise
    """
    word_count = len(summary.split())

    if word_count < min_words:
        raise ValueError(f"Summary too short: {word_count} words (minimum {min_words})")

    if word_count > max_words:
        raise ValueError(f"Summary too long: {word_count} words (maximum {max_words})")

    return True


def validate_takeaways_count(takeaways: List[str], expected: int = 5) -> bool:
    """
    Validate that exactly the expected number of takeaways are provided.

    Args:
        takeaways: List of takeaway strings
        expected: Expected count

    Returns:
        True if valid, raises exception otherwise
    """
    if len(takeaways) != expected:
        raise ValueError(f"Expected {expected} takeaways, got {len(takeaways)}")

    return True


def validate_confidence_score(confidence: float) -> bool:
    """
    Validate that a confidence score is between 0.0 and 1.0.

    Args:
        confidence: Confidence score

    Returns:
        True if valid, raises exception otherwise
    """
    if not 0.0 <= confidence <= 1.0:
        raise ValueError(f"Confidence score must be between 0.0 and 1.0, got {confidence}")

    return True
