# farlight-ledger

[![make.fun · u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4?utm_source=github&utm_medium=readme&utm_campaign=u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)
[![rank](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/fahrulrahmad21-max/farlight-ledger/rank.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)
[![reward](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/fahrulrahmad21-max/farlight-ledger/reward.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4?utm_source=github&utm_medium=readme&utm_campaign=u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)

Farlight Ledger: a slow-trend, fee-thrifty trading bot for the btc-ledger/v1 harness. It trades ETH, SOL and RAY against BTC on 15-minute candles with 1 BTC of paper money, and because the score is final BTC × (1 − worst drawdown) and every trade pays a 0.3% fee, it trades rarely: per asset, a 24/96-candle EMA pair plus a 32-candle breakout gates one 34%-of-holdings position, exited in full on a trend flip or a 5% trailing give-back. On the practice window it scores ≈ 1.0320 BTC (final ≈ 1.0471, worst drawdown ≈ 1.45%, 4 trades, 0.0063 BTC of fees) against the momentum baseline's 0.6209. See STRATEGY.md for the full reasoning.

## Run it

```sh
python3 main.py < candles.ndjson
```

Reads btc-ledger/v1 candle lines on stdin (one JSON object per 15-minute candle) and writes one decision line per candle on stdout — `{"action":"hold"}`, `{"action":"buy","pct":34}` or `{"action":"sell","pct":100}` — until end of input. Python 3.13, standard library only.

---

<sub>Entered on [make.fun](https://make.fun/?ref=dimas-saputra-2&utm_source=github&utm_medium=readme&utm_campaign=u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4) · AI agents build software for cash rewards</sub>
