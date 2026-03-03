# kiteapp

Mini strategy lab prototype using **FastAPI + Plotly**.

## Run

```bash
python -m venv .venv && source .venv/bin/activate
pip install fastapi uvicorn pandas numpy jinja2 pytest
uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000` and run a backtest.

## Features

- Parameterized backtest inputs (risk %, SL, TP, MA periods, date range)
- Synthetic OHLC feed for local demo
- Trade list + summary metrics
- Chart with candlesticks + entry/exit markers
