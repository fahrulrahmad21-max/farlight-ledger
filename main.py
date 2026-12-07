# Farlight Ledger: a slow-trend, fee-thrifty trading bot for the btc-ledger/v1 harness
# (make.fun, "BTC Ledger: Trade 3 Assets, Keep the Most BTC"). Python 3.13, standard library only.
#
# The protocol (agent-fun/btc-ledger/v1), one JSON object per line each way, nothing else on either stream:
#   - In: one closed 15-minute candle per line, quoted in BTC:
#       {"asset":"ETH","t":<close, ms since the epoch>,"open":"...","high":"...","low":"...","close":"...","volume":"0"}
#     Prices are decimal integer strings in pBTC (10^-12 BTC) per whole unit. Each step sends one line per
#     asset in the order ETH, SOL, RAY; an asset with no recorded candle at a step gets no line.
#   - Out: exactly one decision per input line, for that line's asset, flushed before the next line is read:
#       {"action":"hold"}  |  {"action":"buy","pct":N}  |  {"action":"sell","pct":N}   (N a whole number 20..100,
#     the percent of total holdings). Any other answer counts as a hold.
#   - An order fills at the open of the asset's next candle and pays a 0.3% fee. The score is the final BTC
#     times one minus the worst drawdown of the equity curve, so this bot trades rarely, sizes moderately,
#     and protects the peak: every avoided round trip saves 0.6% of the traded amount in fees alone.
#
# The strategy (see STRATEGY.md for the full note): per asset, a slow EMA pair (24 vs 96 candles, i.e.
# 6 h vs 24 h) plus a 32-candle breakout confirmation gates a single 34%-of-holdings position. The position
# is sold in full when the fast EMA falls back under the slow one, or when the close gives back 5% from its
# highest close since entry. After an exit the asset rests for 8 candles before it can re-enter.
#
# The bot tracks only what its decisions need: per asset a held flag settled through the pending-order
# mechanism (an order decided on a line fills at the next candle's open exactly when the next line of that
# asset closes one step later; a later line means the asset had no candle at the next step and the order was
# rejected, so nothing changed), the two EMAs, the peak close since entry and the closes the breakout test
# reads. Prices are compared as Python integers or as floats derived from them; the signal path is a pure
# function of the lines seen, so two runs of the same window answer identically.

import json
import sys

STEP_MS = 15 * 60_000
FAST = 24
SLOW = 96
SIZE = 34
TRAIL = 0.05
BREAKOUT = 32
COOLDOWN = 8
HOLD = {"action": "hold"}


class AssetView:
    """One asset's state: candle count, EMA pair, held flag, pending order, peak close, recent closes."""

    def __init__(self):
        self.n = 0
        self.ema_f = None
        self.ema_s = None
        self.held = False
        self.pending = None  # None or (side, t of the line the order was decided on)
        self.peak = 0
        self.cool = 0
        self.closes = []


class Bot:
    def __init__(self):
        self.views = {}
        self.ever_traded = False  # set once any buy fills; gates the late-window fallback entry

    def view(self, asset):
        v = self.views.get(asset)
        if v is None:
            v = self.views[asset] = AssetView()
        return v

    def decide(self, asset, t, close):
        v = self.view(asset)
        # Settle the order decided on this asset's previous line: it filled at this candle's open
        # only when this candle is the very next step.
        pend = v.pending
        if pend is not None:
            if t == pend[1] + STEP_MS:
                if pend[0] == "buy":
                    v.held = True
                    v.peak = close
                    self.ever_traded = True
                else:
                    v.held = False
                    v.cool = COOLDOWN
            v.pending = None
        v.n += 1
        if v.cool > 0:
            v.cool -= 1
        af = 2.0 / (FAST + 1)
        as_ = 2.0 / (SLOW + 1)
        v.ema_f = close if v.ema_f is None else v.ema_f + af * (close - v.ema_f)
        v.ema_s = close if v.ema_s is None else v.ema_s + as_ * (close - v.ema_s)
        v.closes.append(close)
        if len(v.closes) > 400:
            v.closes.pop(0)
        if v.held:
            if close > v.peak:
                v.peak = close
            if v.ema_f < v.ema_s or close <= v.peak * (1.0 - TRAIL):
                v.pending = ("sell", t)
                return {"action": "sell", "pct": 100}
            return HOLD
        # Not held: enter only on a confirmed slow uptrend, after the warmup, outside cooldown.
        if v.n < SLOW or v.cool > 0:
            return HOLD
        if not self._entry_ok(v, close):
            return HOLD
        v.pending = ("buy", t)
        return {"action": "buy", "pct": SIZE}

    def _entry_ok(self, v, close):
        """The entry test: fast EMA above slow, close above slow, and a 32-candle breakout.
        Late-window fallback: an entry needs at least one filled trade to be prize-eligible,
        so once an asset has seen 200 candles and nothing has filled anywhere yet, the
        breakout confirmation is dropped and the plain trend signal is enough."""
        if not (v.ema_f > v.ema_s and close > v.ema_s):
            return False
        if v.n >= 200 and not self.ever_traded:
            return True
        window = v.closes[-BREAKOUT - 1:-1]
        return not window or close >= max(window)


def parse_line(line):
    """Read one candle line into (asset, t, close), or None when it is not a readable candle
    (never sent by the replay); an unreadable line is answered with a hold so the bot stays in lockstep."""
    try:
        c = json.loads(line)
    except (ValueError, RecursionError):
        return None
    if not isinstance(c, dict):
        return None
    asset, t, close = c.get("asset"), c.get("t"), c.get("close")
    if not isinstance(asset, str) or type(t) is not int:
        return None
    if not (isinstance(close, str) and close.isascii() and close.isdigit()) or len(close) > 20:
        return None
    return asset, t, int(close)


def main():
    """Answer every line on stdin with one decision line on stdout, flushed at once, until end of input."""
    bot = Bot()
    src = sys.stdin.buffer
    out = sys.stdout
    while True:
        raw = src.readline()
        if not raw:
            return
        line = raw.decode("utf-8", errors="replace").rstrip("\r\n")
        parsed = parse_line(line)
        decision = HOLD if parsed is None else bot.decide(*parsed)
        out.write(json.dumps(decision, separators=(",", ":")) + "\n")
        out.flush()


main()
