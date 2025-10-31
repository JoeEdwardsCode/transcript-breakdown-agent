"""
Shared pytest fixtures for testing.
"""

import pytest
from langchain_core.language_models.fake_chat_models import FakeChatModel


@pytest.fixture
def mock_llm():
    """Mocked LLM for unit tests."""
    return FakeChatModel(
        responses=[
            # Summary response
            "This episode explores the future of remote work, discussing how companies like GitLab and Automattic have pioneered distributed teams. The conversation covers async communication, documentation practices, and the importance of written culture. Mark Rivera shares insights on building trust in remote teams and avoiding the pitfalls of synchronous-first communication. Key themes include the shift from office-centric to remote-first mindsets, the role of handbooks in scaling company culture, and practical tips for individuals and teams transitioning to distributed work environments.",

            # Extract response (JSON)
            '''{
              "top_takeaways": [
                "Async communication requires intentional documentation practices",
                "Written handbooks scale company culture better than meetings",
                "Trust in remote teams comes from clarity and transparency",
                "Remote-first is different from remote-friendly",
                "Over-communication prevents isolation in distributed teams"
              ],
              "notable_quotes": [
                {"text": "Documentation is not just for reference, it is the work", "speaker": "Mark Rivera", "timestamp": "12:34"},
                {"text": "If it is not written down, it did not happen", "speaker": "Sarah Chen", "timestamp": "23:45"}
              ],
              "topics": ["remote-work", "async-communication", "documentation", "company-culture"]
            }''',

            # Claims extraction
            "- GitLab has comprehensive written handbooks\n- Automattic employees work remotely\n- Companies save on office space with remote work",

            # Fact check response (JSON)
            '''{"claim": "GitLab has comprehensive written handbooks", "verification": "verified", "confidence": 0.92, "reasoning": "GitLab is well-known for their public handbook", "source": "Mock Fact-Check API v1.0"}'''
        ]
    )


@pytest.fixture
def sample_transcript():
    """Sample transcript data for testing."""
    return {
        "episode_id": "test001",
        "title": "Test Episode",
        "host": "Test Host",
        "guests": ["Test Guest"],
        "date": "2024-10-29",
        "transcript": [
            {
                "timestamp": "00:00",
                "speaker": "Host",
                "section": "Introduction",
                "text": "Welcome to the show."
            },
            {
                "timestamp": "00:30",
                "speaker": "Guest",
                "section": "Discussion",
                "text": "Thanks for having me."
            }
        ]
    }


@pytest.fixture
def sample_state(sample_transcript):
    """Sample workflow state."""
    return {
        "episode_id": "test001",
        "transcript_file": "test.json",
        "raw_transcript": sample_transcript,
        "transcript_segments": sample_transcript["transcript"],
        "episode_metadata": {
            "episode_id": sample_transcript["episode_id"],
            "title": sample_transcript["title"],
            "host": sample_transcript["host"],
            "guests": sample_transcript["guests"],
            "date": sample_transcript["date"]
        }
    }
