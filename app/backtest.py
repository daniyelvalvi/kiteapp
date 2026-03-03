from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timedelta
import random

from app.models import BacktestRequest


@dataclass
class TradeRecord:
    entry_time: str
    exit_time: str
    entry_price: float
    exit_price: float
    sl: float
    tp: float
    qty: float
    pnl: float
    reason: str


def load_ohlc(start_date: str | None = None, end_date: str | None = None, rows: int = 400) -> list[dict]:
    random.seed(42)
    start = datetime(2024, 1, 1)
    candles = []
    price = 20000.0

    for i in range(rows):
        dt = start + timedelta(hours=i)
        drift = random.gauss(0, 18)
        open_ = price + random.gauss(0, 4)
        close = open_ + drift + random.gauss(0, 2)
        high = max(open_, close) + abs(random.gauss(8, 2))
        low = min(open_, close) - abs(random.gauss(8, 2))
        candles.append(
            {
                "datetime": dt,
                "open": round(open_, 2),
                "high": round(high, 2),
                "low": round(low, 2),
                "close": round(close, 2),
            }
        )
        price = close

    if start_date:
        sd = datetime.fromisoformat(start_date)
        candles = [c for c in candles if c["datetime"] >= sd]
    if end_date:
        ed = datetime.fromisoformat(end_date)
        candles = [c for c in candles if c["datetime"] <= ed]

    return candles


def simple_moving_average(values: list[float], period: int) -> list[float | None]:
    out: list[float | None] = [None] * len(values)
    if period <= 0:
        return out

    rolling_sum = 0.0
    for i, v in enumerate(values):
        rolling_sum += v
        if i >= period:
            rolling_sum -= values[i - period]
        if i >= period - 1:
            out[i] = rolling_sum / period
    return out


def _calculate_metrics(trades: list[TradeRecord], equity_curve: list[float], initial_capital: float) -> dict:
    if not trades:
        return {
            "total_trades": 0,
            "win_rate": 0,
            "net_pnl": 0,
            "max_drawdown": 0,
            "expectancy": 0,
            "ending_equity": initial_capital,
        }

    pnls = [t.pnl for t in trades]
    wins = sum(1 for p in pnls if p > 0)
    running_max = equity_curve[0]
    max_dd = 0.0
    for e in equity_curve:
        running_max = max(running_max, e)
        max_dd = min(max_dd, e - running_max)

    return {
        "total_trades": len(trades),
        "win_rate": round(wins / len(trades) * 100, 2),
        "net_pnl": round(sum(pnls), 2),
        "max_drawdown": round(max_dd, 2),
        "expectancy": round(sum(pnls) / len(pnls), 2),
        "ending_equity": round(equity_curve[-1], 2),
    }


def run_backtest(params: BacktestRequest) -> dict:
    candles = load_ohlc(params.start_date, params.end_date)
    if not candles:
        return {"candles": [], "trades": [], "metrics": {}, "equity_curve": []}

    closes = [c["close"] for c in candles]
    fast = simple_moving_average(closes, params.fast_ma)
    slow = simple_moving_average(closes, params.slow_ma)

    in_trade = False
    entry_price = sl = tp = qty = 0.0
    entry_time = ""
    equity = params.initial_capital
    trades: list[TradeRecord] = []
    equity_curve = [equity]

    for i in range(1, len(candles)):
        row = candles[i]
        prev_fast, prev_slow = fast[i - 1], slow[i - 1]
        cur_fast, cur_slow = fast[i], slow[i]

        if None in (prev_fast, prev_slow, cur_fast, cur_slow):
            equity_curve.append(equity)
            continue

        crossover_up = prev_fast <= prev_slow and cur_fast > cur_slow
        crossover_down = prev_fast >= prev_slow and cur_fast < cur_slow

        if not in_trade and crossover_up:
            entry_price = row["close"]
            sl = entry_price - params.sl_points
            tp = entry_price + params.tp_points
            risk_cash = equity * (params.risk_percent / 100)
            qty = max(risk_cash / params.sl_points, 1)
            entry_time = row["datetime"].isoformat(sep=" ")
            in_trade = True

        elif in_trade:
            exit_reason = None
            exit_price = row["close"]

            if row["low"] <= sl:
                exit_reason = "SL"
                exit_price = sl
            elif row["high"] >= tp:
                exit_reason = "TP"
                exit_price = tp
            elif crossover_down:
                exit_reason = "Signal"

            if exit_reason:
                pnl = (exit_price - entry_price) * qty
                equity += pnl
                trades.append(
                    TradeRecord(
                        entry_time=entry_time,
                        exit_time=row["datetime"].isoformat(sep=" "),
                        entry_price=round(entry_price, 2),
                        exit_price=round(exit_price, 2),
                        sl=round(sl, 2),
                        tp=round(tp, 2),
                        qty=round(qty, 2),
                        pnl=round(pnl, 2),
                        reason=exit_reason,
                    )
                )
                in_trade = False

        equity_curve.append(round(equity, 2))

    metrics = _calculate_metrics(trades, equity_curve, params.initial_capital)
    candles_out = [{**c, "datetime": c["datetime"].isoformat(sep=" ")} for c in candles]
    return {
        "candles": candles_out,
        "trades": [asdict(t) for t in trades],
        "metrics": metrics,
        "equity_curve": equity_curve,
    }
