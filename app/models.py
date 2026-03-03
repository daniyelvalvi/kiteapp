from dataclasses import dataclass


@dataclass
class BacktestRequest:
    risk_percent: float = 1.0
    sl_points: float = 20.0
    tp_points: float = 40.0
    initial_capital: float = 100000.0
    start_date: str | None = None
    end_date: str | None = None
    fast_ma: int = 10
    slow_ma: int = 20


@dataclass
class Trade:
    entry_time: str
    exit_time: str
    entry_price: float
    exit_price: float
    sl: float
    tp: float
    qty: float
    pnl: float
    reason: str
