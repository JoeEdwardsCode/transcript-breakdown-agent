"""
Extract node: Extract key notes (takeaways, quotes, topics).
"""

import json
import logging
from typing import Dict, Any

from langchain_anthropic import ChatAnthropic
from src.utils.llm_helpers import invoke_with_logging

logger = logging.getLogger(__name__)


def extract_node(state: Dict[str, Any], llm: ChatAnthropic) -> Dict[str, Any]:
    """
    Extract top 5 takeaways, notable quotes, and topic tags.

    Args:
        state: Current workflow state
        llm: Configured LLM instance

    Returns:
        Updated state with extracted key notes
    """
    logger.info("=== Extract Node ===")

    segments = state["transcript_segments"]
    summary = state["summary"]

    # Format transcript
    transcript_text = "\n\n".join([
        f"[{seg['timestamp']}] {seg['speaker']}: {seg['text']}"
        for seg in segments
    ])

    logger.info("Extracting key notes...")
    logger.debug(f"STAGE: Beginning extraction from {len(segments)} segments")

    # Create prompt
    prompt = f"""Analyze this podcast transcript and extract key insights.

Summary:
{summary}

Transcript:
{transcript_text}

Extract the following in JSON format:
1. "top_takeaways": Exactly 5 actionable takeaways (as list)
2. "notable_quotes": 2-3 memorable quotes with speaker and timestamp (as list of {{text, speaker, timestamp}})
3. "topics": 3-5 topic tags (as list, use kebab-case like "remote-work", "ai-healthcare")

Respond ONLY with valid JSON:

{{
  "top_takeaways": [
    "First key takeaway...",
    "Second key takeaway...",
    "Third key takeaway...",
    "Fourth key takeaway...",
    "Fifth key takeaway..."
  ],
  "notable_quotes": [
    {{"text": "Quote text", "speaker": "Speaker Name", "timestamp": "12:34"}},
    {{"text": "Quote text", "speaker": "Speaker Name", "timestamp": "23:45"}}
  ],
  "topics": ["topic-one", "topic-two", "topic-three"]
}}

JSON:"""

    # Generate extraction
    response = invoke_with_logging(llm, prompt, "Extract key notes (takeaways, quotes, topics)")
    content = response.content.strip()

    # Parse JSON
    try:
        # Try to extract JSON if wrapped in markdown code block
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0].strip()
        elif "```" in content:
            content = content.split("```")[1].split("```")[0].strip()

        extracted = json.loads(content)

        top_takeaways = extracted.get("top_takeaways", [])
        notable_quotes = extracted.get("notable_quotes", [])
        topics = extracted.get("topics", [])

        logger.info(f"Extracted: {len(top_takeaways)} takeaways, {len(notable_quotes)} quotes, {len(topics)} topics")
        logger.debug(f"STAGE: Extraction complete - {len(top_takeaways)} takeaways, {len(notable_quotes)} quotes, {len(topics)} topics")
        logger.debug(f"STAGE: Topics identified: {', '.join(topics)}")

        # Validate takeaways count
        if len(top_takeaways) != 5:
            logger.warning(f"Expected 5 takeaways, got {len(top_takeaways)}")

        return {
            "top_takeaways": top_takeaways[:5],  # Ensure max 5
            "notable_quotes": notable_quotes,
            "topics": topics
        }

    except json.JSONDecodeError as e:
        logger.error(f"Failed to parse extraction JSON: {e}")
        logger.error(f"Content: {content}")

        # Fallback with empty values
        return {
            "top_takeaways": [
                "Unable to extract takeaway 1",
                "Unable to extract takeaway 2",
                "Unable to extract takeaway 3",
                "Unable to extract takeaway 4",
                "Unable to extract takeaway 5"
            ],
            "notable_quotes": [],
            "topics": ["parsing-error"]
        }
