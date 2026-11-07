# TopAI Internet Backtester 0.3.0 — report

> **Do not read this as an exact V21.2 backtest.** The engine uses a 1-minute EMA9/EMA21 trend-pullback-reclaim OHLCV proxy. It cannot reproduce the live strategy's microstructure inputs.

## Data and run coverage
- Symbols requested: 8
- Symbols passing data-quality threshold: 8
- Bars processed per replay (all-candidate path): 21,021,120
- Missing one-minute candles (estimate): 25,920
- Round-trip cost assumption: 16.00 bps = spread 2.00 + fees 11.00 + slippage 3.00

## Signal and barrier diagnostics
- Raw setups detected in all-candidate path: 803,033
- RR-eligible setups detected in independent strict path: 0
- All-candidate path trades: 803,033
- Strict path trades actually opened: 0
- Configured minimum net RR: 1.60
- Maximum net RR at target cap under the 50%-of-target stop floor: 0.897
- Gate feasible under this geometry: NO

## Candle-proxy per-symbol outcomes (independent fixed notional; not a shared account)
- Trades: 803,033
- Net PnL: -1300603.71 USDT
- Win rate: 24.6%
- Profit Factor (net): 0.13
- Average net result: -16.20 bps/trade
- Expectancy: -1.6196 USDT/trade
- Average win/loss: 0.9772 / -2.4663 USDT
- Payoff ratio: 0.40
- Max consecutive losses: 89
- Gross market PnL: -15747.67 USDT
- Spread + slippage: 401517.51 USDT
- Exchange fees: 883338.53 USDT

## Portfolio simulation — all raw proxy candidates
- Candidate trades: 803,033
- Accepted trades: 24,442
- Rejected trades: 778,591
- Net PnL: -9945.62 USDT
- Return: -99.46%
- Realized max drawdown: 99.46%
- Max concurrent positions: 3
- Expectancy: -0.4069 USDT/trade
- Gross / execution cost / fees: -266.60 / 3024.69 / 6654.33 USDT
- Rejections: {'notional_below_minimum': 765398, 'same_direction_limit': 13125, 'max_positions': 68}

## Portfolio simulation — only candidates passing net-RR gate
- Candidate trades: 0
- Accepted trades: 0
- Rejected trades: 0
- Net PnL: +0.00 USDT
- Return: +0.00%
- Realized max drawdown: 0.00%
- Max concurrent positions: 0
- Expectancy: +0.0000 USDT/trade
- Gross / execution cost / fees: +0.00 / 0.00 / 0.00 USDT
- Rejections: {}

## By symbol
| Symbol | Coverage | Bars | All setups | All-path RR pass | All-path trades | Strict-path trades | Strict-path net USDT |
|---|---:|---:|---:|---:|---:|---:|---:|
| BTCUSDT | 99.95% | 2,629,440 | 89,565 | 0 | 89,565 | 0 | +0.00 |
| ETHUSDT | 99.95% | 2,629,440 | 98,807 | 0 | 98,807 | 0 | +0.00 |
| BNBUSDT | 99.95% | 2,629,440 | 95,526 | 0 | 95,526 | 0 | +0.00 |
| SOLUSDT | 99.67% | 2,622,240 | 108,352 | 0 | 108,352 | 0 | +0.00 |
| XRPUSDT | 99.67% | 2,622,240 | 98,248 | 0 | 98,248 | 0 | +0.00 |
| DOGEUSDT | 99.95% | 2,629,440 | 103,733 | 0 | 103,733 | 0 | +0.00 |
| ADAUSDT | 99.95% | 2,629,440 | 100,236 | 0 | 100,236 | 0 | +0.00 |
| LINKUSDT | 99.95% | 2,629,440 | 108,566 | 0 | 108,566 | 0 | +0.00 |

## Cost sensitivity — shared-capital portfolio, all proxy candidates

| Cost multiplier | RT cost bps | Accepted trades | Net PnL USDT | Return | Realized DD |
|---:|---:|---:|---:|---:|---:|
| 1.00× | 16.00 | 24,442 | -9945.62 | -99.46% | 99.46% |
| 1.25× | 20.00 | 19,867 | -9945.64 | -99.46% | 99.46% |
| 1.50× | 24.00 | 16,712 | -9945.62 | -99.46% | 99.46% |
| 2.00× | 32.00 | 12,662 | -9945.66 | -99.46% | 99.46% |

## Monthly portfolio results (proxy, realized exits)

| Month | Trades | Net USDT | Win rate | PF |
|---|---:|---:|---:|---:|
| 2021-11 | 8486 | -5539.35 | 26.4% | 0.14 |
| 2021-12 | 10023 | -4139.65 | 25.8% | 0.16 |
| 2022-01 | 5933 | -266.62 | 23.9% | 0.12 |

## Data-quality notes

- **BTCUSDT:** coverage 99.95%, missing≈1,440, invalid=0, duplicates/out-of-order=0, portfolio eligible=yes
- **ETHUSDT:** coverage 99.95%, missing≈1,440, invalid=0, duplicates/out-of-order=0, portfolio eligible=yes
- **BNBUSDT:** coverage 99.95%, missing≈1,440, invalid=0, duplicates/out-of-order=0, portfolio eligible=yes
- **SOLUSDT:** coverage 99.67%, missing≈8,640, invalid=0, duplicates/out-of-order=0, portfolio eligible=yes
- **XRPUSDT:** coverage 99.67%, missing≈8,640, invalid=0, duplicates/out-of-order=0, portfolio eligible=yes
- **DOGEUSDT:** coverage 99.95%, missing≈1,440, invalid=0, duplicates/out-of-order=0, portfolio eligible=yes
- **ADAUSDT:** coverage 99.95%, missing≈1,440, invalid=0, duplicates/out-of-order=0, portfolio eligible=yes
- **LINKUSDT:** coverage 99.95%, missing≈1,440, invalid=0, duplicates/out-of-order=0, portfolio eligible=yes

## Interpretation and limitations
- 1-minute OHLCV only; no historical publicTrade aggressor stream or L2 orderbook snapshots/deltas.
- EMA9/EMA21 + pullback/reclaim is a candle proxy, not a line-by-line port of V21.2 strategy code.
- Candle direction is not true aggressor-side flow; it cannot reconstruct OFI, microprice or depth imbalance.
- Spread and slippage are fixed assumptions; no historical spread, impact curve or partial fills.
- No funding, mark-price liquidation, queue priority, latency or real execution acknowledgements.
- When TP and SL are both hit inside one candle, stop is assumed first; the intrabar sequence is unknown.
- Universe selected from currently listed/current-turnover contracts; delisted historical winners/losers are absent.
- The shared-account layer overlays per-symbol candidate paths, not one fully interleaved state machine; a locally simulated trade can suppress later same-symbol setups before portfolio rejection, so opportunity counts can be conservative.
- OHLC intrabar exits are timestamped at bar end (gap exits at bar open) because their exact intrabar time is unknowable; this avoids freeing portfolio slots prematurely.
- Drawdown is realized-equity drawdown from trade exits, not full intratrade mark-to-market drawdown.
- No parameter optimization is performed. Treat all results as exploratory, not proof of a profitable strategy.

## Output files
- `summary.json` — machine-readable metrics and config
- `REPORT_RU.md` — this report
- `trades.csv` — every simulated proxy trade per symbol
- `portfolio_trades.csv` — shared-account accepted and rejected proxy trades
- `strict_trades.csv` — separate symbol replay; RR-rejected candidates never occupy a simulated position
- `strict_portfolio_trades.csv` — strict-gate candidates on the shared-account overlay
- `equity_curve.csv` — realized portfolio exit events
- `data_quality.json` — coverage and integrity audit
- `cache/` — resumable downloaded candle pages

Official data source: Binance Vision public USD-M Futures archives (`data.binance.vision`); monthly/daily ZIPs contain Futures Kline OHLCV rows and optional SHA-256 `.CHECKSUM` sidecars.