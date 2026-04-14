# Layer 2R — Normalization Rules

## 1. Why Normalization Exists

Raw price movement is not comparable across time.

Normalization ensures that:
- a big move today
- is judged relative to what is normal for this ALT

---

## 2. Normalization Baseline

Baseline is derived from:
- ALT’s historical response magnitudes
- Same window configuration
- Historical closed data only

BTC data must NOT be included in baseline calculation.

---

## 3. Normalized Output Meaning

- Value near 0 → muted response
- Value near 1 → typical response
- Value > 1 → unusually large response

These labels are descriptive only.

---

## 4. Scaling Constraints

- Normalization must be monotonic
- No clipping into “good/bad” buckets
- No percentile labels exposed to user

---

## 5. Forbidden Normalization

- Cross-ALT normalization
- Market-wide volatility normalization
- Regime-aware scaling

Layer 2R is intentionally simple and local.
