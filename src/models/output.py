"""
Output data models for JSON and Markdown generation.
"""

from typing import List, Dict, Any
from pydantic import BaseModel, Field


class NotableQuote(BaseModel):
    """A notable quote from the episode."""

    text: str = Field(..., description="Quote text")
    speaker: str = Field(..., description="Who said it")
    timestamp: str = Field(..., description="When it was said")


class KeyNotes(BaseModel):
    """Key notes extracted from the episode."""

    top_takeaways: List[str] = Field(..., description="Top 5 takeaways", max_length=5)
    notable_quotes: List[NotableQuote] = Field(..., description="Notable quotes")
    topics: List[str] = Field(..., description="Topics discussed")


class FactCheck(BaseModel):
    """Fact-check result for a claim."""

    claim: str = Field(..., description="The claim being verified")
    verification: str = Field(..., description="Verification status: verified, possibly_inaccurate, unverifiable")
    confidence: float = Field(..., description="Confidence score 0.0-1.0", ge=0.0, le=1.0)
    reasoning: str = Field(..., description="Reasoning for the verdict")
    source: str = Field(..., description="Source of verification")


class EpisodeAnalysis(BaseModel):
    """Complete analysis output for an episode."""

    episode_id: str = Field(..., description="Episode identifier")
    title: str = Field(..., description="Episode title")
    summary: str = Field(..., description="200-300 word summary")
    key_notes: KeyNotes = Field(..., description="Key notes and insights")
    fact_checks: List[FactCheck] = Field(..., description="Fact-check results")

    def to_markdown(self) -> str:
        """Generate Markdown representation."""
        md = f"# Episode Analysis: {self.title}\n\n"
        md += f"**Episode ID**: {self.episode_id}\n\n"

        md += "## Summary\n\n"
        md += f"{self.summary}\n\n"

        md += "## Key Notes\n\n"
        md += "### Top 5 Takeaways\n\n"
        for i, takeaway in enumerate(self.key_notes.top_takeaways, 1):
            md += f"{i}. {takeaway}\n"
        md += "\n"

        if self.key_notes.notable_quotes:
            md += "### Notable Quotes\n\n"
            for quote in self.key_notes.notable_quotes:
                md += f"> \"{quote.text}\"\n"
                md += f"> — {quote.speaker} ({quote.timestamp})\n\n"

        md += "### Topics Discussed\n\n"
        md += " • ".join(f"`{topic}`" for topic in self.key_notes.topics)
        md += "\n\n"

        md += "## Fact-Check Results\n\n"
        md += "| Claim | Verification | Confidence |\n"
        md += "|-------|--------------|------------|\n"

        for fc in self.fact_checks:
            symbol = {
                "verified": "✅",
                "possibly_inaccurate": "⚠️",
                "unverifiable": "❓"
            }.get(fc.verification, "❓")

            md += f"| {fc.claim} | {symbol} {fc.verification.replace('_', ' ').title()} | {fc.confidence:.2f} |\n"

        return md
