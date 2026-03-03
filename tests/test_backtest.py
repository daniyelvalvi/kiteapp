from app.backtest import run_backtest
from app.models import BacktestRequest


def test_backtest_payload_shape():
    result = run_backtest(BacktestRequest())

    assert "candles" in result
    assert "trades" in result
    assert "metrics" in result
    assert "equity_curve" in result
    assert isinstance(result["candles"], list)
    assert isinstance(result["trades"], list)


def test_backtest_metrics_values():
    result = run_backtest(BacktestRequest(risk_percent=1.5, sl_points=15, tp_points=30))

    assert result["metrics"]["total_trades"] >= 0
    assert result["metrics"]["ending_equity"] > 0
