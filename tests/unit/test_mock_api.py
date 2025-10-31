"""
Unit tests for mock fact-checking API.
"""

import pytest
from src.utils.mock_api import mock_fact_check_api


def test_mock_api_returns_dict():
    """Test that mock API returns a dictionary."""
    result = mock_fact_check_api("Test claim")

    assert isinstance(result, dict)
    assert "claim" in result
    assert "verification" in result
    assert "confidence" in result
    assert "source" in result
    assert "request_id" in result


def test_mock_api_deterministic():
    """Test that mock API returns consistent results for same claim."""
    claim = "GitLab has written handbooks"

    result1 = mock_fact_check_api(claim)
    result2 = mock_fact_check_api(claim)

    assert result1["verification"] == result2["verification"]
    assert result1["confidence"] == result2["confidence"]
    assert result1["request_id"] == result2["request_id"]


def test_mock_api_verification_types():
    """Test that mock API returns valid verification types."""
    claims = [
        "Test claim 1",
        "Test claim 2",
        "Test claim 3",
        "Test claim 4",
        "Test claim 5"
    ]

    for claim in claims:
        result = mock_fact_check_api(claim)
        assert result["verification"] in ["verified", "unverifiable", "possibly_inaccurate"]


def test_mock_api_confidence_range():
    """Test that confidence scores are in valid range."""
    claims = [f"Test claim {i}" for i in range(10)]

    for claim in claims:
        result = mock_fact_check_api(claim)
        assert 0.0 <= result["confidence"] <= 1.0


def test_mock_api_preserves_claim():
    """Test that API preserves the original claim."""
    claim = "This is a test claim about something"
    result = mock_fact_check_api(claim)

    assert result["claim"] == claim
