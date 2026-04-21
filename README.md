# 📊 Stoxara AI

Stoxara AI is a production-ready, modular Streamlit web app for stock market analysis with live data.

## Features
- Live stock data from Yahoo Finance on each query
- Minimum 1 month historical chart
- Structured insights: trend, probability range, risk level
- Why-analysis mode using latest ticker news context
- Optional LLM explanation via OpenAI API key
- Slow-query logging for performance tuning

## Architecture
- **Data Layer**: `stoxara/data_layer.py`
- **Logic Layer**: `stoxara/logic_layer.py`
- **AI Layer**: `stoxara/ai_layer.py`
- **UI Layer**: `app.py`

## Run locally
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Environment variables
- `OPENAI_API_KEY` (optional): Enables LLM-generated explanations.

## Notes
- No hardcoded market datasets are used.
- Data refreshes automatically on every query.
- If any upstream API fails, the app shows a safe fallback error message.
