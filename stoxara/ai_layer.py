from __future__ import annotations

from openai import OpenAI

from stoxara.config import SETTINGS
from stoxara.logic_layer import InsightResult


class ExplanationService:
    """Generates calm, probability-based narrative with optional LLM support."""

    def __init__(self) -> None:
        self.client = OpenAI(api_key=SETTINGS.openai_api_key) if SETTINGS.openai_api_key else None

    def generate_stock_explanation(self, ticker: str, insight: InsightResult) -> str:
        prompt = (
            f"You are a financial analysis assistant. Ticker: {ticker}. "
            f"Trend: {insight.trend}. Volatility: {insight.volatility:.2f}. Risk: {insight.risk_level}. "
            "Write 2 concise professional sentences with cautious language and no guarantees."
        )
        llm_response = self._try_llm(prompt)
        if llm_response:
            return llm_response

        return (
            f"The current pattern for {ticker} appears {insight.trend.lower()}, while volatility is around "
            f"{insight.volatility:.2f}, indicating {insight.risk_level.lower()} risk conditions. "
            "Short-term movement can still shift with broader market sentiment and sector-specific updates."
        )

    def generate_why_explanation(self, ticker: str, insight: InsightResult, news_items: list[dict]) -> str:
        headlines = "; ".join(item["title"] for item in news_items[:3])
        prompt = (
            f"Ticker: {ticker}. Trend: {insight.trend}. Volatility: {insight.volatility:.2f}. "
            f"News: {headlines}. Explain possible reasons for downside pressure in 3 sentences. "
            "Use phrases 'Possible reasons include' and 'This may be influenced by'. "
            "Avoid presenting speculation as fact."
        )
        llm_response = self._try_llm(prompt)
        if llm_response:
            return llm_response

        if headlines:
            return (
                "Possible reasons include recent negative sentiment reflected in price weakness and elevated uncertainty. "
                f"This may be influenced by current headlines such as: {headlines}. "
                "The move could also reflect broader market risk-off behavior rather than a single confirmed event."
            )

        return (
            "Possible reasons include short-term selling pressure, profit booking, or cautious sentiment around macro factors. "
            "This may be influenced by broader market volatility and sector-level weakness. "
            "Without a confirmed company-specific trigger, the decline should be treated as context-dependent."
        )

    def _try_llm(self, prompt: str) -> str | None:
        if not self.client:
            return None

        try:
            response = self.client.responses.create(
                model=SETTINGS.openai_model,
                input=prompt,
                max_output_tokens=130,
            )
            return (response.output_text or "").strip() or None
        except Exception:  # noqa: BLE001
            return None
