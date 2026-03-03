async function runBacktest() {
  const payload = {
    risk_percent: Number(document.getElementById('risk').value),
    sl_points: Number(document.getElementById('sl').value),
    tp_points: Number(document.getElementById('tp').value),
    fast_ma: Number(document.getElementById('fast').value),
    slow_ma: Number(document.getElementById('slow').value),
    start_date: document.getElementById('start').value || null,
    end_date: document.getElementById('end').value || null,
  };

  const response = await fetch('/api/backtest', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify(payload)
  });
  const result = await response.json();

  renderChart(result.candles, result.trades);
  renderMetrics(result.metrics);
  renderTrades(result.trades);
}

function renderChart(candles, trades) {
  const x = candles.map(c => c.datetime);
  const trace = {
    x,
    open: candles.map(c => c.open),
    high: candles.map(c => c.high),
    low: candles.map(c => c.low),
    close: candles.map(c => c.close),
    type: 'candlestick',
    name: 'Price'
  };

  const markers = trades.flatMap((t) => ([
    {
      x: [t.entry_time], y: [t.entry_price], mode: 'markers', type: 'scatter',
      marker: {color: 'green', size: 9, symbol: 'triangle-up'}, name: 'Entry'
    },
    {
      x: [t.exit_time], y: [t.exit_price], mode: 'markers', type: 'scatter',
      marker: {color: 'red', size: 9, symbol: 'triangle-down'}, name: 'Exit'
    }
  ]));

  Plotly.newPlot('chart', [trace, ...markers], {margin: {t: 20}});
}

function renderMetrics(metrics) {
  document.getElementById('metrics').innerHTML = `
    <h5>Metrics</h5>
    <div>Total Trades: <b>${metrics.total_trades ?? 0}</b></div>
    <div>Win Rate: <b>${metrics.win_rate ?? 0}%</b></div>
    <div>Net PnL: <b>${metrics.net_pnl ?? 0}</b></div>
    <div>Max Drawdown: <b>${metrics.max_drawdown ?? 0}</b></div>
    <div>Expectancy: <b>${metrics.expectancy ?? 0}</b></div>
    <div>Ending Equity: <b>${metrics.ending_equity ?? 0}</b></div>
  `;
}

function renderTrades(trades) {
  const tbody = document.querySelector('#trades-table tbody');
  tbody.innerHTML = trades.map(t => `
    <tr>
      <td>${t.entry_time}</td><td>${t.exit_time}</td><td>${t.entry_price}</td>
      <td>${t.exit_price}</td><td>${t.pnl}</td><td>${t.reason}</td>
    </tr>
  `).join('');
}

runBacktest();
