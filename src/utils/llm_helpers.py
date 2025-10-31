"""
LLM utility functions for logging and debugging.
"""

import logging
from typing import Any

logger = logging.getLogger(__name__)


def invoke_with_logging(llm: Any, prompt: str, description: str = "LLM call") -> Any:
    """
    Invoke LLM with automatic debug logging of prompt and response.

    Args:
        llm: LLM instance (ChatAnthropic or ChatOpenAI)
        prompt: Prompt text to send
        description: Human-readable description of this LLM call

    Returns:
        LLM response object

    Example:
        >>> from src.utils.llm_helpers import invoke_with_logging
        >>> response = invoke_with_logging(llm, prompt, "Generate summary")
        >>> summary = response.content.strip()
    """
    logger.debug("=" * 60)
    logger.debug(f"LLM Call: {description}")
    logger.debug("=" * 60)
    logger.debug("PROMPT:")
    logger.debug(prompt)
    logger.debug("-" * 60)

    response = llm.invoke(prompt)

    logger.debug("RESPONSE:")
    logger.debug(response.content)

    # If response contains reasoning markers, highlight them
    content_lower = response.content.lower()
    reasoning_markers = ['reasoning:', 'step ', 'analysis:', 'because', 'therefore', 'first,', 'second,', 'finally,']
    if any(marker in content_lower for marker in reasoning_markers):
        logger.debug("-" * 60)
        logger.debug("⚡ Response contains reasoning steps (see above)")

    logger.debug("=" * 60)

    return response
