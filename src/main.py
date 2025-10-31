"""
CLI entry point for the podcast analysis system.
"""

import argparse
import sys
from pathlib import Path

from src.utils.logger import setup_logger
from src.config import config
from src.app import get_app


def main():
    """Main CLI entry point."""
    # Setup argument parser
    parser = argparse.ArgumentParser(
        description="Agentic Podcast Analysis System - Process podcast transcripts",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python -m src.main --input ep001_remote_work.json
  python -m src.main --input ep002_ai_healthcare.json --log-level DEBUG
        """
    )

    parser.add_argument(
        "--input",
        "-i",
        required=True,
        help="Path to transcript JSON file"
    )

    parser.add_argument(
        "--log-level",
        "-l",
        default="INFO",
        choices=["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"],
        help="Logging level (default: INFO)"
    )

    parser.add_argument(
        "--output-dir",
        "-o",
        default="outputs",
        help="Output directory for generated files (default: outputs)"
    )

    args = parser.parse_args()

    # Setup logger
    logger = setup_logger(level=args.log_level)

    # Validate input file
    input_path = Path(args.input)
    if not input_path.exists():
        logger.error(f"Input file not found: {args.input}")
        sys.exit(1)

    if not input_path.suffix == ".json":
        logger.error(f"Input file must be JSON: {args.input}")
        sys.exit(1)

    # Validate configuration
    try:
        config.validate()
    except ValueError as e:
        logger.error(f"Configuration error: {e}")
        sys.exit(1)

    # Log startup info
    logger.info("=" * 60)
    logger.info("Agentic Podcast Analysis System")
    logger.info("=" * 60)
    logger.info(f"Input file: {args.input}")
    logger.info(f"Output directory: {args.output_dir}")

    # Show correct LLM configuration based on USE_LOCAL_MODEL
    if config.USE_LOCAL_MODEL:
        logger.info(f"LLM Provider: Local Model (OpenAI-compatible)")
        logger.info(f"Model: {config.LOCAL_MODEL_NAME}")
        logger.info(f"Endpoint: {config.LOCAL_MODEL_URL}")
    else:
        logger.info(f"LLM Provider: Anthropic Claude")
        logger.info(f"Model: {config.LLM_MODEL}")

    logger.info(f"Log level: {args.log_level}")
    logger.info("=" * 60)

    try:
        # Run workflow
        logger.info("Starting workflow execution...")

        initial_state = {
            "transcript_file": str(input_path.absolute())
        }

        # Get workflow (lazy initialization ensures env vars are loaded first)
        workflow = get_app()
        result = workflow.invoke(initial_state)

        # Log results
        logger.info("=" * 60)
        logger.info("Workflow completed successfully!")
        logger.info("=" * 60)
        logger.info(f"Episode ID: {result['episode_id']}")
        logger.info(f"Summary: {len(result['summary'].split())} words")
        logger.info(f"Takeaways: {len(result['top_takeaways'])}")
        logger.info(f"Quotes: {len(result['notable_quotes'])}")
        logger.info(f"Topics: {len(result['topics'])}")
        logger.info(f"Fact-checks: {len(result['fact_checks'])}")
        logger.info("-" * 60)
        logger.info(f"JSON output: {result['output_json']}")
        logger.info(f"Markdown output: {result['output_markdown']}")
        logger.info("=" * 60)

        return 0

    except Exception as e:
        logger.error(f"Workflow failed: {e}", exc_info=True)
        return 1


if __name__ == "__main__":
    sys.exit(main())
