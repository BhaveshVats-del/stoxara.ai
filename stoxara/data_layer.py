from __future__ import annotations

from dataclasses import dataclass

import pandas as pd
import yfinance as yf


@dataclass
class StockSnapshot:
    ticker: str
    price: float
    history: pd.DataFrame


class DataUnavailableError(Exception):
    pass


class InvalidStockError(Exception):
    pass


class StockDataService:
    """Fetches live stock data from Yahoo Finance."""

    def get_stock_snapshot(self, ticker: str, period: str = "1mo") -> StockSnapshot:
        symbol = ticker.strip().upper()
        if not symbol:
            raise InvalidStockError("Ticker is empty")

        ticker_obj = yf.Ticker(symbol)
        history = ticker_obj.history(period=period, interval="1d", auto_adjust=True)

        if history.empty or "Close" not in history.columns:
            raise InvalidStockError("Invalid stock symbol")

        latest_price = float(history["Close"].iloc[-1])

        return StockSnapshot(ticker=symbol, price=latest_price, history=history)


class NewsService:
    """Fetches latest financial context via Yahoo Finance's news feed."""

    def get_relevant_news(self, ticker: str, limit: int = 5) -> list[dict]:
        try:
            items = yf.Ticker(ticker).news or []
        except Exception as exc:  # noqa: BLE001
            raise DataUnavailableError("News source unavailable") from exc

        parsed = []
        for item in items[:limit]:
            parsed.append(
                {
                    "title": item.get("title", "Untitled"),
                    "publisher": item.get("publisher", "Unknown source"),
                    "link": item.get("link", ""),
                }
            )
        return parsed
