from __future__ import annotations

import time

import plotly.express as px
import streamlit as st

from stoxara.ai_layer import ExplanationService
from stoxara.config import SETTINGS
from stoxara.data_layer import DataUnavailableError, InvalidStockError, NewsService, StockDataService
from stoxara.logic_layer import AnalysisEngine
from stoxara.utils import extract_ticker, is_general_question, is_why_query, log_slow_query, simulate_thinking_delay


st.set_page_config(page_title="Stoxara AI", page_icon="📊", layout="wide")
st.title(SETTINGS.app_title)

stock_service = StockDataService()
news_service = NewsService()
analysis_engine = AnalysisEngine()
explanation_service = ExplanationService()

query = st.text_input("Ask about a stock (e.g., RELIANCE.NS, TCS.NS) or a market question")
submit = st.button("Analyze")

if submit and query:
    start = time.perf_counter()
    with st.spinner("Stoxara is analyzing the market…"):
        simulate_thinking_delay()

        if is_general_question(query):
            st.info(
                "A stock represents partial ownership in a company. "
                "Its price moves based on company performance, market sentiment, and economic factors."
            )
            st.caption("This is not financial advice. Market investments carry risk.")
        else:
            ticker = extract_ticker(query)
            if not ticker:
                st.error("Invalid stock name, please try again")
            else:
                try:
                    snapshot = stock_service.get_stock_snapshot(ticker, SETTINGS.min_history_period)
                    insight = analysis_engine.compute_insights(snapshot.history)

                    history_df = snapshot.history.reset_index()
                    fig = px.line(
                        history_df,
                        x="Date",
                        y="Close",
                        title=f"{snapshot.ticker} - Last 1 Month Price",
                    )
                    st.plotly_chart(fig, use_container_width=True)

                    if is_why_query(query):
                        news_items = news_service.get_relevant_news(snapshot.ticker)
                        explanation = explanation_service.generate_why_explanation(snapshot.ticker, insight, news_items)
                    else:
                        explanation = explanation_service.generate_stock_explanation(snapshot.ticker, insight)

                    st.subheader("Insights")
                    st.markdown(f"Trend: {insight.trend}")
                    st.markdown(f"Probability of Upward Movement: {insight.upward_probability}%")
                    st.markdown(f"Risk Level: {insight.risk_level}")

                    st.subheader("Explanation")
                    st.write(explanation)

                    st.subheader("Suggested Action")
                    st.write(
                        "Consider monitoring price behavior and upcoming news before making decisions. "
                        "A staggered, risk-managed approach may be more prudent than aggressive positioning."
                    )

                    st.caption("This is not financial advice. Market investments carry risk.")

                except InvalidStockError:
                    st.error("Invalid stock name, please try again")
                except DataUnavailableError:
                    st.error("Data temporarily unavailable")
                except Exception:  # noqa: BLE001
                    st.error("Data temporarily unavailable")

    elapsed = time.perf_counter() - start
    log_slow_query(query, elapsed)
