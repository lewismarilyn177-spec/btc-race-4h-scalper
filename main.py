#!/usr/bin/env python3
# btc-race-4h entry: Micro-Lot Dip Reversion scalper.
#
# The race pays the 50 highest net PnLs among bots that trade at least 20 times
# in 4 hours, and a full-size round trip costs ~26 bps against the pool's depth.
# Small lots cut the impact term hard (a $150 lot pays ~2 bps of impact vs ~28
# for a $1000 lot), so this bot flips many small mean-reversion lots instead of
# one big momentum position:
#
#   - Signal: z = close vs EMA(m) in bps. Enter long when z <= -D (a dip).
#   - Lot: fixed LOTSIZ_BPS of equity (small -> low impact per round trip).
#   - Take profit at +TP bps over the entry close; stop at -SL bps under it.
#   - Re-enter on the very next bar that dips (no cooldown, the bar count is the
#     ranking gate).
#
# Determinism: integer arithmetic on closes only; no clock, no randomness.

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars

M = 40
D = 12
TP = 30
SL = 45
LOTSIZ_BPS = 1500   # lot size (bps of equity at entry)
DEEP = 55
MAX_SLIPPAGE_BPS = 300

closes = []
ema = None
entry_ref = None
pending_sell = False
ema_prev = None
ema240 = None

def on_batch(state, batch):
    global ema, entry_ref, pending_sell, ema240
    symbol = state.hello["symbols"][0]["symbol"]
    for fill in batch.get("fills", []):
        if fill.get("status", "filled") != "filled":
            continue
        if fill.get("side") == "sell":
            pending_sell = False
    close = state.close(symbol)
    if close is None:
        return []
    closes.append(close)
    if state.warming_up:
        return []
    global ema_prev
    if ema is None:
        ema = close
    ema_prev = ema
    ema = ema + (close - ema) // M
    if ema240 is None:
        ema240 = close
    ema240 = ema240 + (close - ema240) // 240
    held = state.positions.get(symbol)

    if held is not None and held.qty > 0 and not pending_sell:
        if entry_ref is not None:
            up = (close - entry_ref) * 10000 // entry_ref
            if up >= TP or up <= -SL:
                pending_sell = True
                return [{"side": "sell", "symbol": symbol, "qty": held.qty,
                         "max_slippage_bps": MAX_SLIPPAGE_BPS}]
        return []

    if (held is None or held.qty == 0) and not pending_sell:
        z = (close - ema) * 10000 // ema
        uptrend = ema240 is not None and close > ema240
        if (z <= -D and uptrend or z <= -DEEP) and state.cash >= 100_000_000:
            amt = state.equity * LOTSIZ_BPS // 10000
            if amt > state.cash:
                amt = state.cash
            if amt < 100_000_000:
                amt = 100_000_000
            entry_ref = close
            return [{"side": "buy", "symbol": symbol, "notional_quote_units": amt,
                     "max_slippage_bps": MAX_SLIPPAGE_BPS}]
    return []

def on_done(state, done):
    pass

makefun_bars.run(on_batch, on_done=on_done)
