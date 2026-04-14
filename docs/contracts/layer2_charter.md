# Layer 2 Charter — ALT vs BTC Relative Strength

## Purpose
Layer 2 measures how an ALT performs relative to BTC over the same time window.
It answers only one question:

“How does ALT behave compared to BTC?”

## Scope
- Inputs: ALT/USDT candles, BTC/USDT candles
- Output: ALT vs BTC relative strength series
- Timeframe: Historical, closed data only

## Non-Goals
- No trading signals
- No predictions
- No timing analysis (Layer 2.5 handles that)
- No clustering (Layer 3 handles that)

## Ownership
- Design & rules: ChatGPT
- Implementation: Antigravity

## Dependency
Layer 2 depends only on Layer 1 data.
Layer 2.5 is BLOCKED until Layer 2 outputs exist.
