from __future__ import annotations

import random
import re
import time
from datetime import datetime
from pathlib import Path

from stoxara.config import SETTINGS


def extract_ticker(query: str) -> str | None:
    patterns = [r"\b[A-Z]{1,6}(?:\.[A-Z]{1,3})?\b", r"\b[a-z]{1,6}(?:\.[a-z]{1,3})?\b"]
    for pattern in patterns:
        match = re.search(pattern, query)
        if match:
            return match.group(0).upper()
    return None


def is_why_query(query: str) -> bool:
    q = query.lower()
    return "why" in q and ("fall" in q or "down" in q)


def is_general_question(query: str) -> bool:
    q = query.strip().lower()
    return q.startswith("what is a stock") or q in {"what is stock", "what is a stock?"}


def simulate_thinking_delay() -> None:
    time.sleep(random.uniform(2, 4))


def log_slow_query(query: str, elapsed_seconds: float) -> None:
    if elapsed_seconds <= SETTINGS.slow_query_threshold_seconds:
        return

    path = Path(SETTINGS.slow_query_log_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.utcnow().isoformat()
    with path.open("a", encoding="utf-8") as handle:
        handle.write(f"{timestamp}\t{elapsed_seconds:.2f}s\t{query}\n")
