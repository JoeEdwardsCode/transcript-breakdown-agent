"""
Unit tests for LangGraph nodes.
"""

import pytest
import json
import tempfile
from pathlib import Path

from src.nodes.parse_node import parse_node
from src.nodes.summarize_node import summarize_node
from src.nodes.extract_node import extract_node
from src.nodes.output_node import output_node


def test_parse_node(sample_transcript):
    """Test parse node with valid transcript."""
    # Create temporary transcript file
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        json.dump(sample_transcript, f)
        temp_path = f.name

    try:
        state = {"transcript_file": temp_path}
        result = parse_node(state)

        assert "raw_transcript" in result
        assert "transcript_segments" in result
        assert "episode_metadata" in result
        assert "episode_id" in result

        assert result["episode_id"] == "test001"
        assert len(result["transcript_segments"]) == 2

    finally:
        Path(temp_path).unlink()


def test_summarize_node(sample_state, mock_llm):
    """Test summarize node with mocked LLM."""
    result = summarize_node(sample_state, mock_llm)

    assert "summary" in result
    assert isinstance(result["summary"], str)
    assert len(result["summary"]) > 0


def test_extract_node(sample_state, mock_llm):
    """Test extract node with mocked LLM."""
    state = {
        **sample_state,
        "summary": "Test summary"
    }

    result = extract_node(state, mock_llm)

    assert "top_takeaways" in result
    assert "notable_quotes" in result
    assert "topics" in result

    assert isinstance(result["top_takeaways"], list)
    assert isinstance(result["notable_quotes"], list)
    assert isinstance(result["topics"], list)


def test_output_node(sample_state, tmp_path):
    """Test output node generates files."""
    # Prepare complete state
    state = {
        **sample_state,
        "summary": "Test summary with at least two hundred words to meet the minimum requirement for episode analysis output. This summary discusses the main themes and insights from the podcast episode, providing a comprehensive overview of the discussion topics covered by the host and guests. The episode explores various aspects of the subject matter, offering valuable takeaways for listeners interested in this particular field of study and research.",
        "top_takeaways": [
            "Takeaway 1",
            "Takeaway 2",
            "Takeaway 3",
            "Takeaway 4",
            "Takeaway 5"
        ],
        "notable_quotes": [
            {"text": "Quote 1", "speaker": "Speaker", "timestamp": "01:23"}
        ],
        "topics": ["topic1", "topic2"],
        "fact_checks": [
            {
                "claim": "Test claim",
                "verification": "verified",
                "confidence": 0.9,
                "reasoning": "Test reasoning",
                "source": "Test source"
            }
        ]
    }

    # Change to temp directory
    import os
    original_dir = os.getcwd()
    os.chdir(tmp_path)

    try:
        result = output_node(state)

        assert "output_json" in result
        assert "output_markdown" in result

        # Verify files were created
        json_path = Path(result["output_json"])
        md_path = Path(result["output_markdown"])

        assert json_path.exists()
        assert md_path.exists()

        # Verify JSON content
        with open(json_path) as f:
            data = json.load(f)
            assert data["episode_id"] == "test001"

        # Verify Markdown content
        with open(md_path) as f:
            content = f.read()
            assert "Episode Analysis" in content
            assert "test001" in content

    finally:
        os.chdir(original_dir)
