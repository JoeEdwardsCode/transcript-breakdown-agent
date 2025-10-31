"""
Mock fact-checking API that simulates external verification service.

In production, this would be replaced with real API calls like:
- Google Fact Check Tools API
- ClaimReview structured data
- Custom fact-checking service
"""

import hashlib
import time
from typing import Dict, Any


def mock_fact_check_api(claim: str) -> Dict[str, Any]:
    """
    Mock fact-checking API that simulates external verification service.

    Args:
        claim: Factual claim to verify

    Returns:
        Dict with verification result, confidence score, and metadata

    Example:
        >>> result = mock_fact_check_api("GitLab has written handbooks")
        >>> print(result)
        {
            "claim": "GitLab has written handbooks",
            "verification": "verified",
            "confidence": 0.87,
            "source": "Mock Fact-Check API v1.0",
            "request_id": "mock_12345"
        }
    """
    # Simulate network latency
    time.sleep(0.1)

    # Generate deterministic but varied results based on claim content
    # Uses hash for consistency (same claim = same result)
    claim_hash = int(hashlib.md5(claim.encode()).hexdigest(), 16)

    # Distribute results: ~40% verified, ~30% unverifiable, ~30% possibly_inaccurate
    verification_types = ["verified", "unverifiable", "possibly_inaccurate"]
    verification = verification_types[claim_hash % 3]

    # Generate confidence score based on verification type
    if verification == "verified":
        # High confidence: 0.80-0.95
        confidence = 0.80 + (claim_hash % 15) / 100
    elif verification == "unverifiable":
        # Medium confidence: 0.45-0.55
        confidence = 0.45 + (claim_hash % 10) / 100
    else:  # possibly_inaccurate
        # Lower confidence: 0.35-0.45
        confidence = 0.35 + (claim_hash % 10) / 100

    return {
        "claim": claim,
        "verification": verification,
        "confidence": round(confidence, 2),
        "source": "Mock Fact-Check API v1.0",
        "request_id": f"mock_{claim_hash % 100000}"
    }
