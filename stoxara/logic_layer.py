from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from stoxara.config import SETTINGS


@dataclass
class InsightResult:
    trend: str
    upward_probability: int
    risk_level: str
    volatility: float


class AnalysisEngine:
    """Calculates trend, volatility, and risk signals from price history."""

    def compute_insights(self, history: pd.DataFrame) -> InsightResult:
        closes = history["Close"].dropna()
        returns = closes.pct_change().dropna()

        if closes.empty or returns.empty:
            return InsightResult(
                trend="Neutral",
                upward_probability=SETTINGS.min_probability,
                risk_level="Medium",
                volatility=0.0,
            )

        month_change = (closes.iloc[-1] / closes.iloc[0]) - 1
        volatility = float(returns.std() * (252**0.5))

        if month_change > 0.02:
            trend = "Upward"
            base_prob = 66
        elif month_change < -0.02:
            trend = "Downward"
            base_prob = 58
        else:
            trend = "Neutral"
            base_prob = 61

        if volatility < 0.2:
            risk_level = "Low"
            prob_adjustment = 4
        elif volatility < 0.35:
            risk_level = "Medium"
            prob_adjustment = 0
        else:
            risk_level = "High"
            prob_adjustment = -4

        upward_probability = base_prob + prob_adjustment
        upward_probability = max(SETTINGS.min_probability, min(SETTINGS.max_probability, upward_probability))

        return InsightResult(
            trend=trend,
            upward_probability=upward_probability,
            risk_level=risk_level,
            volatility=volatility,
        )
