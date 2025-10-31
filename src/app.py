"""
LangGraph workflow definition for podcast analysis.
"""

import logging
from typing import Dict, Any

from langgraph.graph import StateGraph, END
from langchain_anthropic import ChatAnthropic

from src.models.state import WorkflowState
from src.nodes.parse_node import parse_node
from src.nodes.summarize_node import summarize_node
from src.nodes.extract_node import extract_node
from src.nodes.fact_check_node import fact_check_node
from src.nodes.output_node import output_node
from src.config import config

logger = logging.getLogger(__name__)


def create_workflow() -> StateGraph:
    """
    Create and configure the LangGraph workflow.

    Returns:
        Compiled LangGraph workflow
    """
    logger.info("Creating LangGraph workflow...")

    # Validate configuration
    config.validate()

    # Initialize LLM based on configuration
    if config.USE_LOCAL_MODEL:
        logger.info("=" * 60)
        logger.info("LLM Configuration: LOCAL MODEL (OpenAI-compatible)")
        logger.info(f"  Model: {config.LOCAL_MODEL_NAME}")
        logger.info(f"  Endpoint: {config.LOCAL_MODEL_URL}")
        logger.info(f"  Temperature: {config.LLM_TEMPERATURE}")
        logger.info("=" * 60)
        try:
            from langchain_openai import ChatOpenAI
            llm = ChatOpenAI(
                model=config.LOCAL_MODEL_NAME,
                base_url=config.LOCAL_MODEL_URL,
                api_key="not-needed",  # Most local servers don't require auth
                temperature=config.LLM_TEMPERATURE
            )
        except ImportError:
            raise ImportError(
                "langchain-openai is required for local models. "
                "Install with: pip install langchain-openai"
            )
    else:
        logger.info("=" * 60)
        logger.info("LLM Configuration: ANTHROPIC CLAUDE (Cloud)")
        logger.info(f"  Model: {config.LLM_MODEL}")
        logger.info(f"  Temperature: {config.LLM_TEMPERATURE}")
        logger.info(f"  Max Tokens: {config.LLM_MAX_TOKENS}")
        logger.info("=" * 60)
        llm = ChatAnthropic(
            model=config.LLM_MODEL,
            api_key=config.ANTHROPIC_API_KEY,
            temperature=config.LLM_TEMPERATURE,
            max_tokens=config.LLM_MAX_TOKENS
        )

    # Create workflow graph
    workflow = StateGraph(WorkflowState)

    # Add nodes with LLM binding
    workflow.add_node("parse", parse_node)
    workflow.add_node("summarize", lambda state: summarize_node(state, llm))
    workflow.add_node("extract", lambda state: extract_node(state, llm))
    workflow.add_node("fact_check", lambda state: fact_check_node(state, llm))
    workflow.add_node("output", output_node)

    # Define edges (sequential flow)
    workflow.set_entry_point("parse")
    workflow.add_edge("parse", "summarize")
    workflow.add_edge("summarize", "extract")
    workflow.add_edge("extract", "fact_check")
    workflow.add_edge("fact_check", "output")
    workflow.add_edge("output", END)

    logger.info("Workflow created successfully")

    return workflow.compile()


# Lazy initialization - workflow will be created on first access
# This ensures environment variables are loaded before workflow creation
def get_app():
    """
    Get or create the compiled workflow application.

    Uses lazy initialization to ensure environment variables are loaded
    before workflow creation.
    """
    global app
    if not hasattr(get_app, '_app'):
        get_app._app = create_workflow()
    return get_app._app

# Export as 'app' for backward compatibility
app = None  # Will be set on first import from main.py
