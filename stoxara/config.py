from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    app_title: str = "📊 Stoxara AI"
    min_history_period: str = "1mo"
    max_probability: int = 75
    min_probability: int = 55
    slow_query_threshold_seconds: float = 7.0
    slow_query_log_path: str = "logs/slow_queries.log"
    openai_model: str = "gpt-4o-mini"
    openai_api_key: str | None = os.getenv("OPENAI_API_KEY")


SETTINGS = Settings()
