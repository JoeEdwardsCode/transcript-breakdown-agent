"""
Parse node: Load and validate transcript JSON.
"""

import json
import logging
from pathlib import Path
from typing import Dict, Any

from src.models.transcript import PodcastTranscript
from src.utils.validators import validate_transcript_file

logger = logging.getLogger(__name__)


def parse_node(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    Load and validate transcript JSON file.

    Args:
        state: Current workflow state containing transcript_file path

    Returns:
        Updated state with parsed transcript data
    """
    logger.info("=== Parse Node ===")

    transcript_file = state["transcript_file"]
    logger.info(f"Loading transcript from: {transcript_file}")

    # Validate file
    validate_transcript_file(transcript_file)

    # Load JSON
    with open(transcript_file, 'r') as f:
        raw_transcript = json.load(f)

    # Validate with Pydantic
    transcript = PodcastTranscript(**raw_transcript)

    logger.info(f"Episode ID: {transcript.episode_id}")
    logger.info(f"Title: {transcript.title}")
    logger.info(f"Segments: {len(transcript.transcript)}")

    return {
        "raw_transcript": raw_transcript,
        "transcript_segments": [seg.dict() for seg in transcript.transcript],
        "episode_metadata": transcript.metadata.dict(),
        "episode_id": transcript.episode_id
    }
