"""
Transcript data models using Pydantic for validation.
"""

from typing import List, Optional
from pydantic import BaseModel, Field


class TranscriptSegment(BaseModel):
    """Single segment of transcript with speaker and timing."""

    timestamp: str = Field(..., description="Timestamp in format HH:MM or HH:MM:SS")
    speaker: str = Field(..., description="Speaker name (Host, Guest name, etc.)")
    section: str = Field(..., description="Section of the episode (Introduction, Discussion, etc.)")
    text: str = Field(..., description="Spoken text content")


class EpisodeMetadata(BaseModel):
    """Metadata about the podcast episode."""

    episode_id: str = Field(..., description="Unique episode identifier")
    title: str = Field(..., description="Episode title")
    host: str = Field(..., description="Host name")
    guests: List[str] = Field(default_factory=list, description="Guest names")
    date: Optional[str] = Field(None, description="Episode date")


class PodcastTranscript(BaseModel):
    """Complete podcast transcript with metadata."""

    episode_id: str = Field(..., description="Unique episode identifier")
    title: str = Field(..., description="Episode title")
    host: str = Field(..., description="Host name")
    guests: List[str] = Field(default_factory=list, description="Guest names")
    date: Optional[str] = Field(None, description="Episode date")
    transcript: List[TranscriptSegment] = Field(..., description="Transcript segments")

    @property
    def metadata(self) -> EpisodeMetadata:
        """Extract metadata from transcript."""
        return EpisodeMetadata(
            episode_id=self.episode_id,
            title=self.title,
            host=self.host,
            guests=self.guests,
            date=self.date
        )
