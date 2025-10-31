"""
Fact-check node: Verify claims using mock API + LLM reasoning.
"""

import json
import logging
from typing import Dict, Any, List

from langchain_anthropic import ChatAnthropic
from src.utils.mock_api import mock_fact_check_api
from src.utils.llm_helpers import invoke_with_logging

logger = logging.getLogger(__name__)


def fact_check_node(state: Dict[str, Any], llm: ChatAnthropic) -> Dict[str, Any]:
    """
    Identify and verify factual claims using mock fact-checking API.

    Args:
        state: Current workflow state
        llm: Configured LLM instance

    Returns:
        Updated state with fact-checks
    """
    logger.info("=== Fact-Check Node ===")

    segments = state["transcript_segments"]
    summary = state["summary"]

    # Step 1: Extract verifiable claims
    transcript_text = "\n\n".join([
        f"[{seg['timestamp']}] {seg['speaker']}: {seg['text']}"
        for seg in segments
    ])

    extract_claims_prompt = f"""Identify verifiable factual claims from this podcast transcript.

Transcript:
{transcript_text}

List verifiable claims (facts about companies, products, statistics, regulations, etc.).
Exclude opinions and subjective statements.
Provide 3-5 specific claims.

Claims:"""

    logger.info("Extracting verifiable claims...")
    logger.debug(f"STAGE: Analyzing {len(segments)} transcript segments for verifiable claims")

    response = invoke_with_logging(llm, extract_claims_prompt, "Extract verifiable claims")

    # Parse claims (simple line-by-line)
    claims = [
        line.strip().lstrip('-•123456789. ')
        for line in response.content.split('\n')
        if line.strip() and not line.strip().startswith('#')
    ][:10]  # Limit to 10 claims

    logger.info(f"Identified {len(claims)} verifiable claims")
    logger.debug(f"STAGE: Extracted {len(claims)} claims for verification")
    for i, claim in enumerate(claims, 1):
        logger.debug(f"  Claim {i}: {claim[:80]}{'...' if len(claim) > 80 else ''}")

    # Step 2: Verify each claim using mock API
    fact_checks = []

    for i, claim in enumerate(claims, 1):
        logger.debug(f"Verifying claim: {claim}")
        logger.debug(f"STAGE: Verifying claim {i}/{len(claims)}: {claim[:60]}{'...' if len(claim) > 60 else ''}")

        # Call mock fact-checking API (simulates external service)
        api_result = mock_fact_check_api(claim)
        logger.debug(f"API Response: {api_result}")
        logger.debug(f"STAGE: API verdict for claim {i}: {api_result['verification']} (confidence: {api_result['confidence']:.2f})")

        # LLM synthesizes API result + reasoning for final verdict
        verify_prompt = f"""Analyze this claim using the fact-checking API result and your reasoning.

Claim: {claim}

Fact-Checking API Result:
{json.dumps(api_result, indent=2)}

Provide your analysis in JSON format:
{{
  "claim": "{claim}",
  "verification": "verified" | "possibly_inaccurate" | "unverifiable",
  "confidence": 0.0-1.0,
  "reasoning": "brief explanation combining API result with your analysis",
  "source": "Mock Fact-Check API v1.0"
}}

JSON:"""

        response = invoke_with_logging(llm, verify_prompt, f"Verify claim: {claim[:50]}...")
        content = response.content.strip()

        try:
            # Try to extract JSON if wrapped in markdown
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0].strip()
            elif "```" in content:
                content = content.split("```")[1].split("```")[0].strip()

            fact_check = json.loads(content)
            fact_checks.append(fact_check)
            logger.debug(f"STAGE: Claim {i} final verdict: {fact_check['verification']} (confidence: {fact_check.get('confidence', 'N/A')})")

        except json.JSONDecodeError:
            logger.warning(f"Failed to parse fact-check for: {claim}")
            # Use API result directly if LLM parsing fails
            fact_checks.append({
                "claim": claim,
                "verification": api_result["verification"],
                "confidence": api_result["confidence"],
                "reasoning": f"API returned {api_result['verification']} with confidence {api_result['confidence']}",
                "source": api_result["source"]
            })

    logger.info(f"Completed fact-checking: {len(fact_checks)} claims processed")
    verified_count = sum(1 for fc in fact_checks if fc['verification'] == 'verified')
    unverifiable_count = sum(1 for fc in fact_checks if fc['verification'] == 'unverifiable')
    inaccurate_count = sum(1 for fc in fact_checks if fc['verification'] == 'possibly_inaccurate')
    logger.info(f"Verified: {verified_count}, Unverifiable: {len(fact_checks) - verified_count}")
    logger.debug(f"STAGE: Fact-checking complete - Verified: {verified_count}, Unverifiable: {unverifiable_count}, Possibly Inaccurate: {inaccurate_count}")

    return {
        "extracted_claims": claims,
        "fact_checks": fact_checks
    }
