from __future__ import annotations

import logging
import sys
from typing import Optional

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables / .env.

    All variables are prefixed with `API_TESTGEN_`, e.g.:

      API_TESTGEN_OPENAI_API_KEY=sk-...
      API_TESTGEN_OPENAI_MODEL_ID=gpt-4.1-mini
      API_TESTGEN_LOG_LEVEL=INFO
    """

    model_config = SettingsConfigDict(
        env_prefix="API_TESTGEN_",
        env_file=".env",
        extra="ignore",
    )

    openai_api_key: str
    openai_model_id: str = "gpt-4.1-mini"
    log_level: str = "INFO"


settings = Settings()


def configure_logging(level: Optional[str] = None) -> None:
    """
    Configure root logging with a simple, readable format:

        08:13:54 | INFO | message...

    If `level` is provided, it overrides the value from settings.
    """
    log_level_name = (level or settings.log_level or "INFO").upper()
    log_level = getattr(logging, log_level_name, logging.INFO)

    root = logging.getLogger()

    # If logging is already configured, just bump levels.
    if root.handlers:
        root.setLevel(log_level)
        for handler in root.handlers:
            handler.setLevel(log_level)
        return

    handler = logging.StreamHandler(sys.stdout)
    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)s | %(message)s",
        datefmt="%H:%M:%S",
    )
    handler.setFormatter(formatter)

    root.addHandler(handler)
    root.setLevel(log_level)
