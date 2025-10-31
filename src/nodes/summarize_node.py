"""
Summarize node: Generate 200-300 word episode summary.
"""

import logging
from typing import Dict, Any

from langchain_anthropic import ChatAnthropic
from src.utils.llm_helpers import invoke_with_logging

logger = logging.getLogger(__name__)


def summarize_node(state: Dict[str, Any], llm: ChatAnthropic) -> Dict[str, Any]:
    """
    Generate a 200-300 word summary capturing core themes.

    Args:
        state: Current workflow state
        llm: Configured LLM instance

    Returns:
        Updated state with summary
    """
    logger.info("=== Summarize Node ===")

    segments = state["transcript_segments"]
    metadata = state["episode_metadata"]

    # Format transcript for LLM
    transcript_text = "\n\n".join([
        f"[{seg['timestamp']}] {seg['speaker']}: {seg['text']}"
        for seg in segments
    ])

    logger.info(f"Generating summary for {len(segments)} segments...")
    logger.debug(f"STAGE: Processing transcript with {len(transcript_text.split())} words")

    # Create prompt
    prompt = f"""Analyze this podcast transcript and create a concise summary.

Episode: {metadata['title']}
Host: {metadata['host']}
Guests: {', '.join(metadata['guests'])}

Transcript:
{transcript_text}

Instructions:
- Write a 200-300 word summary
- Capture core themes and key discussions
- Focus on main outcomes and insights
- Write in third person, past tense
- Be objective and professional

Summary:"""

    # Generate summary
    response = invoke_with_logging(llm, prompt, "Generate episode summary")
    summary = response.content.strip()

    # Log word count
    word_count = len(summary.split())
    logger.info(f"Generated summary: {word_count} words")
    logger.debug(f"STAGE: Summary generation complete - {word_count} words")

    if word_count < 200 or word_count > 300:
        logger.warning(f"Summary word count outside target range (200-300): {word_count}")

    return {
        "summary": summary
    }
