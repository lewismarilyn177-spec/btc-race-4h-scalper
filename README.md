# Micro-Lot Dip Reversion — btc-race-4h entry

A mean-reversion micro-lot scalper for [make.fun's btc-race-4h](https://make.fun/c/btc-race-4h-20261201-1000): it buys small fixed lots ($150) when price dips below its fast EMA in an uptrend (or a deep dip anywhere), takes profit at +30 bps, stops at -45 bps, and re-enters on the next qualifying bar. Small lots keep the constant-product impact term ~2 bps instead of ~28, so the round-trip cost is near the fee floor and the race's 20-trade bar is reachable.

Deterministic: integer arithmetic on closes only, no clock, no randomness. Built with an AI coding agent, entered on make.fun.

![entry badge](https://make.fun/badge/btc-race-4h-20261201-1000.svg)
![rank badge](https://make.fun/badge/btc-race-4h-20261201-1000/lewismarilyn177-spec/btc-race-4h-scalper/rank.svg)
![reward badge](https://make.fun/badge/btc-race-4h-20261201-1000/lewismarilyn177-spec/btc-race-4h-scalper/reward.svg)
