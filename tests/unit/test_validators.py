"""
Unit tests for validation utilities.
"""

import pytest
import json
import tempfile
from pathlib import Path

from src.utils.validators import (
    validate_transcript_file,
    validate_summary_word_count,
    validate_takeaways_count,
    validate_confidence_score
)


def test_validate_transcript_file_valid():
    """Test validation with valid transcript file."""
    transcript = {
        "episode_id": "test001",
        "title": "Test",
        "host": "Host",
        "transcript": [{"timestamp": "00:00", "speaker": "Host", "section": "Intro", "text": "Hello"}]
    }

    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        json.dump(transcript, f)
        temp_path = f.name

    try:
        assert validate_transcript_file(temp_path) is True
    finally:
        Path(temp_path).unlink()


def test_validate_transcript_file_not_found():
    """Test validation with non-existent file."""
    with pytest.raises(FileNotFoundError):
        validate_transcript_file("nonexistent.json")


def test_validate_transcript_file_not_json():
    """Test validation with non-JSON file."""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
        f.write("not json")
        temp_path = f.name

    try:
        with pytest.raises(ValueError, match="must be JSON"):
            validate_transcript_file(temp_path)
    finally:
        Path(temp_path).unlink()


def test_validate_summary_word_count_valid():
    """Test validation with valid word count."""
    summary = " ".join(["word"] * 250)
    assert validate_summary_word_count(summary) is True


def test_validate_summary_word_count_too_short():
    """Test validation with too few words."""
    summary = " ".join(["word"] * 100)

    with pytest.raises(ValueError, match="too short"):
        validate_summary_word_count(summary)


def test_validate_summary_word_count_too_long():
    """Test validation with too many words."""
    summary = " ".join(["word"] * 400)

    with pytest.raises(ValueError, match="too long"):
        validate_summary_word_count(summary)


def test_validate_takeaways_count_valid():
    """Test validation with correct number of takeaways."""
    takeaways = ["T1", "T2", "T3", "T4", "T5"]
    assert validate_takeaways_count(takeaways) is True


def test_validate_takeaways_count_invalid():
    """Test validation with incorrect number."""
    takeaways = ["T1", "T2", "T3"]

    with pytest.raises(ValueError, match="Expected 5"):
        validate_takeaways_count(takeaways)


def test_validate_confidence_score_valid():
    """Test validation with valid confidence scores."""
    assert validate_confidence_score(0.0) is True
    assert validate_confidence_score(0.5) is True
    assert validate_confidence_score(1.0) is True


def test_validate_confidence_score_invalid():
    """Test validation with invalid confidence scores."""
    with pytest.raises(ValueError, match="between 0.0 and 1.0"):
        validate_confidence_score(-0.1)

    with pytest.raises(ValueError, match="between 0.0 and 1.0"):
        validate_confidence_score(1.1)
