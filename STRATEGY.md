# Strategy — Farlight Ledger

The score is **final BTC × (1 − worst drawdown)**, and every trade pays a 0.3% fee
(0.6% per round trip). On 15-minute candles the assets move ~0.2–0.35% per candle, so
churn is fatal: the kit's own one-candle momentum baseline makes 440 trades on the
practice window, pays 0.232 BTC in fees, and scores 0.621. This bot is built the
opposite way — trade rarely, size moderately, protect the peak.

## Rules the bot follows (per asset: ETH, SOL, RAY against BTC)

- **Trend gate.** Two exponential moving averages of the close, fast 24 candles (6 h)
  and slow 96 candles (24 h). No position is opened before the slow average exists.
- **Entry.** When the fast average is above the slow one, the close is above the slow
  one, and the close also breaks the highest close of the previous 32 candles, buy
  **34% of total holdings**. At most one position per asset; three full sleeves use
  most of the balance without ever depending on a single asset.
- **Exit.** Sell **100%** when either the fast average falls back under the slow one
  (the trend is over) or the close gives back **5% from its highest close since
  entry** (a trailing stop that caps the equity curve's drawdown, which the score
  multiplies by). After an exit the asset rests for 8 candles before re-entering, so
  a whipsaw cannot stack round trips.
- **Late-window fallback.** An entry needs at least one filled trade to be eligible
  for a prize. If nothing has filled by an asset's 200th candle, the breakout
  confirmation is dropped and the plain trend signal is enough, so a quiet or
  sideways window still produces a trade.

## Why this shape

- Fees scale with turnover; the whole design minimises the number of round trips
  (4 trades on the 288-step practice window, 0.0063 BTC of fees).
- The drawdown multiplier punishes deep exposure in a falling market: in a
  time-reversed copy of the practice window the trend gate stays out almost
  entirely (worst-case score ≈ 0.977–0.984 across the practice window, its two
  halves, and the reversed window), while an unprotected buy-and-hold of the same
  size falls to ≈ 0.86 in the reversed window.
- Everything is a deterministic function of the candle lines — no randomness, no
  clock, no state outside the lines seen — so the two graded executions agree
  decision for decision.

## Practice result (kit grader, dev window 2026-12-01 → 2026-12-04)

Final BTC ≈ 1.0471, worst drawdown ≈ 1.45%, score ≈ 1.0320 BTC — against the
momentum baseline's 0.6209 and buy-and-hold's ≈ 1.0415 with none of its downside
protection. Practice scores do not count toward the places; the final replays a
fresh window recorded after entries close.
