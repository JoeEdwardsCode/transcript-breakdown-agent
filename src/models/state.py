"""
LangGraph state schema for the podcast analysis workflow.
"""

from typing import TypedDict, List, Dict, Any, Optional


class WorkflowState(TypedDict, total=False):
    """
    State passed between LangGraph nodes.

    total=False allows optional fields.
    """

    # Input
    transcript_file: str  # Path to input JSON file

    # Parse node outputs
    raw_transcript: Dict[str, Any]  # Raw JSON data
    transcript_segments: List[Dict[str, str]]  # Parsed segments
    episode_metadata: Dict[str, Any]  # Episode metadata
    episode_id: str

    # Summarize node outputs
    summary: str  # 200-300 word summary

    # Extract node outputs
    top_takeaways: List[str]  # Top 5 takeaways
    notable_quotes: List[Dict[str, str]]  # Quotes with timestamps
    topics: List[str]  # Topic tags

    # Fact-check node outputs
    extracted_claims: List[str]  # Claims extracted from transcript
    fact_checks: List[Dict[str, Any]]  # Fact-check results

    # Output node outputs
    output_json: str  # Path to generated JSON file
    output_markdown: str  # Path to generated Markdown file

    # Error handling
    errors: Optional[List[str]]  # Any errors encountered
