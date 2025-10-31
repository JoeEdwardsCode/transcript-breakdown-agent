"""
Output node: Generate JSON and Markdown outputs.
"""

import json
import logging
from pathlib import Path
from typing import Dict, Any

from src.models.output import EpisodeAnalysis, KeyNotes, NotableQuote, FactCheck

logger = logging.getLogger(__name__)


def output_node(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    Generate JSON and Markdown outputs.

    Args:
        state: Complete workflow state

    Returns:
        Updated state with output paths
    """
    logger.info("=== Output Node ===")

    episode_id = state["episode_id"]
    metadata = state["episode_metadata"]

    # Build structured output
    key_notes = KeyNotes(
        top_takeaways=state["top_takeaways"],
        notable_quotes=[
            NotableQuote(**quote) if isinstance(quote, dict) else quote
            for quote in state["notable_quotes"]
        ],
        topics=state["topics"]
    )

    fact_checks = [
        FactCheck(**fc) if isinstance(fc, dict) else fc
        for fc in state["fact_checks"]
    ]

    analysis = EpisodeAnalysis(
        episode_id=episode_id,
        title=metadata["title"],
        summary=state["summary"],
        key_notes=key_notes,
        fact_checks=fact_checks
    )

    # Create outputs directory if needed
    output_dir = Path("outputs")
    output_dir.mkdir(exist_ok=True)

    # Generate JSON output
    json_path = output_dir / f"{episode_id}.json"
    with open(json_path, 'w') as f:
        json.dump(analysis.dict(), f, indent=2)

    logger.info(f"Generated JSON: {json_path}")

    # Generate Markdown output
    markdown_path = output_dir / f"{episode_id}.md"
    markdown_content = analysis.to_markdown()

    with open(markdown_path, 'w') as f:
        f.write(markdown_content)

    logger.info(f"Generated Markdown: {markdown_path}")

    return {
        "output_json": str(json_path),
        "output_markdown": str(markdown_path)
    }
