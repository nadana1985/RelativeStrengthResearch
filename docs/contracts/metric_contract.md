# RelativeStrengthResearch — Metric Contract

## 0. Metric Design Invariants
- Metrics are descriptive, not prescriptive
- Closed historical data only
- Window-bounded
- Asset-local
- Must not imply action

---

## 1. Time Window Semantics
All metrics operate on:
[start_ts, end_ts] (inclusive, inclusive)

If the full window does not exist → metric is INVALID.

---

## 2. Price Series

### Base
- ALT_USDT(t)
- BTC_USDT(t)

Same timeframe, closed candles only.

### ALT/BTC
Preferred: Direct ALT/BTC  
Fallback: ALT_USDT / BTC_USDT  

No interpolation. No smoothing.

---

## 3. Metrics

### M1 — Absolute Return
Return_X = (Close(end) / Close(start)) - 1

Computed for:
- ALT_USDT
- BTC_USDT
- ALT_BTC

---

### M2 — Relative Performance
RelativePerformance = Return_ALT_BTC

---

### M3 — Delta vs BTC
Delta_vs_BTC = Return_ALT_USDT - Return_BTC_USDT

If sign mismatch with Return_ALT_BTC → flag ConsistencyWarning.

---

### M4 — Relative Strength Curve
RS(t) = ALT_BTC(t)

Visualization only.

---

## 4. Ranking Rules
Primary: RelativePerformance (descending)  
Tie-breakers:
1. Longer window coverage
2. Alphabetical symbol order

---

## 5. Invalidations
Metric = INVALID if:
- Missing start or end candle
- Window overlaps pre-listing
- Timestamp misalignment
- BTC price ≤ 0

---

## 6. Forbidden Metrics
❌ Moving averages  
❌ Rolling windows  
❌ Momentum  
❌ Volatility  
❌ Normalization  
❌ Z-scores  

---

## 7. Output Schema
{
  symbol,
  window_start,
  window_end,
  return_alt_usdt,
  return_btc_usdt,
  return_alt_btc,
  delta_vs_btc,
  flags[],
  validity_status
}
