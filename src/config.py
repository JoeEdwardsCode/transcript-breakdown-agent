"""
Configuration management for the podcast analysis system.
"""

import os
from typing import Optional


class Config:
    """Application configuration loaded from environment variables."""

    # LLM Configuration
    ANTHROPIC_API_KEY: Optional[str] = os.getenv("ANTHROPIC_API_KEY")
    LLM_MODEL: str = os.getenv("LLM_MODEL", "claude-sonnet-4-20250514")
    LLM_TEMPERATURE: float = float(os.getenv("LLM_TEMPERATURE", "0.7"))
    LLM_MAX_TOKENS: int = int(os.getenv("LLM_MAX_TOKENS", "4096"))

    # Local Model Configuration (optional)
    USE_LOCAL_MODEL: bool = os.getenv("USE_LOCAL_MODEL", "false").lower() == "true"
    LOCAL_MODEL_URL: str = os.getenv("LOCAL_MODEL_URL", "http://localhost:11434")
    LOCAL_MODEL_NAME: str = os.getenv("LOCAL_MODEL_NAME", "llama2")

    # Logging Configuration
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")

    # Output Configuration
    OUTPUT_DIR: str = os.getenv("OUTPUT_DIR", "outputs")

    @classmethod
    def validate(cls):
        """Validate required configuration."""
        if not cls.USE_LOCAL_MODEL and not cls.ANTHROPIC_API_KEY:
            raise ValueError(
                "ANTHROPIC_API_KEY required when USE_LOCAL_MODEL=false. "
                "Set the environment variable or use a local model."
            )

    @classmethod
    def get_llm_config(cls) -> dict:
        """Get LLM configuration dictionary."""
        if cls.USE_LOCAL_MODEL:
            return {
                "model": cls.LOCAL_MODEL_NAME,
                "base_url": cls.LOCAL_MODEL_URL,
                "temperature": cls.LLM_TEMPERATURE
            }
        else:
            return {
                "model": cls.LLM_MODEL,
                "api_key": cls.ANTHROPIC_API_KEY,
                "temperature": cls.LLM_TEMPERATURE,
                "max_tokens": cls.LLM_MAX_TOKENS
            }


# Create singleton instance
config = Config()
