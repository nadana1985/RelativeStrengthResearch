# Layer 2R — Edge Case Handling

## 1. Zero or Near-Zero BTC Move

## 1. Zero or Near-Zero BTC Move

The BTC minimum move threshold is **absolute BTC return ≥ 0.50%**.

If BTC absolute return is < 0.50% over the 1D BTC Move Window:
- Layer 2R computation **MUST be skipped**
- No output is emitted for that event

---

## 2. Illiquid ALT

If ALT shows:
- missing candles
- zero volume
- extreme gaps

Then:
- Mark output as invalid
- Do not substitute values

---

## 3. Wicks vs Bodies

Implementation must define clearly:
- whether wicks are included
- or body-only movement is used

This choice must be consistent and documented.

---

## 4. Extreme Spikes

Single-candle spikes:
- must be included
- must not be smoothed
- must not be capped

Normalization handles extremity, not logic.

---

## 5. Missing Data

If any required candle is missing:
- computation must abort for that event
