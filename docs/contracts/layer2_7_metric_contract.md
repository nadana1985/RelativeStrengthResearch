# Layer 2.7 – Metric Contract

## 1. Input Requirements

Mandatory:
- OHLCV data
- Confirmed fractals (3-3)
- Swing highs and lows
- Layer 2.6 regime state

Optional:
- ATR
- Range compression metrics
- Volume metrics

---

## 2. Submetrics

### 2.1 BADM – Bull Acceleration Depth Model
Measures impulse strength and pullback shallowness.
Output: strength_score (0–100)

### 2.2 BDDM – Bull Distribution Drift Model
Measures structural deterioration during distribution.
Output: exhaustion_score (0–100)

### 2.3 BLE – Breakout Liquidity Efficiency
Measures breakout follow-through.
Output: breakout_efficiency (0–100)

### 2.4 BCE – Bull Continuation Efficiency
Measures continuation success rate.
Output: continuation_score (0–100)


### 2.5 Compression Model
Measures volatility contraction and expansion probability.
Output: compression_score (0–100)

### 2.6 CTLE – Counter-Trend Leg Expansion

Status: Implemented module (Layer 4)

Description:
Measures asset-level divergence strength during BTC counter-trend segments
as defined by Layer 2.6 regime state.

Constraints:
- Must not influence regime state.
- Must not modify Layer 2.6 outputs.
- Must remain deterministic.
- May perform cross-sectional ranking AFTER per-asset metric computation.

Ownership:
CTLE is implemented in Layer 4 as a cross-sectional divergence factor.
Layer 2.7 does not compute, modify, or own CTLE.
Layer 2.7 MUST NOT consume CTLE output (Circular Dependency Prevention).


## 3. Normalization

All scores must be:
- Deterministically computed
- Normalized 0–100
- Comparable across assets
- Free from future data leakage
