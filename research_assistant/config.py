from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()


def _secret(name: str, default: str = "") -> str:
    """Read an environment variable, then fall back to Streamlit Secrets."""
    value = os.getenv(name)
    if value:
        return value
    try:
        import streamlit as st

        return str(st.secrets.get(name, default))
    except (ImportError, FileNotFoundError, KeyError):
        return default


@dataclass(frozen=True, slots=True)
class Settings:
    database_path: Path
    app_mode: str
    openai_api_key: str
    openai_model: str
    max_agent_steps: int = 4
    max_search_results: int = 5

    @classmethod
    def from_env(cls) -> Settings:
        mode = _secret("APP_MODE", "demo").strip().lower()
        if mode not in {"demo", "live"}:
            mode = "demo"
        return cls(
            database_path=Path(_secret("DATABASE_PATH", "data/papers.db")),
            app_mode=mode,
            openai_api_key=_secret("OPENAI_API_KEY"),
            openai_model=_secret("OPENAI_MODEL", "gpt-4o-mini"),
        )

    @property
    def live_ai_enabled(self) -> bool:
        return self.app_mode == "live" and bool(self.openai_api_key)
