# Layer 2.5 — BTC Environment Definition

Status: AUTHORITATIVE  
Scope: Layer 2.5 ONLY  
Audience: Research / Engineering  
Blocking: YES

---

## Purpose

This document defines how BTC market environments
are classified in Layer 2.5.

Layer 2.5 exists to answer one question only:

“What was BTC doing during this historical window?”

The output of this layer is a single canonical label
describing BTC’s market environment.

---

## Canonical Output

Layer 2.5 MUST emit exactly one field:

btc_environment_label

Allowed values (closed set):

- BTC_FALLING
- BTC_FLAT
- BTC_CHOPPY
- BTC_WEAK_UPTREND
- BTC_STRONG_WITH_DOMINANCE

No other values are permitted.

---

## Input Data

Layer 2.5 operates on:

- BTC OHLCV data only
- Window-bounded historical data

Layer 2.5 MUST NOT:
- Use future data
- Use ALT-specific signals for interpretation
- Predict future price movement

---

## Classification Dimensions (Internal)

Layer 2.5 MAY internally compute:

- Direction (trend slope / net return)
- Volatility (ATR, range expansion)
- Market texture (flat vs choppy)
- Relative dominance proxy (BTC vs ALT performance, if available)

These internal measures MUST NOT be exposed downstream.

---

## Environment Definitions (Conceptual)

### BTC_FALLING
BTC exhibits a persistent negative trend.
Direction dominates over noise.

### BTC_FLAT
BTC exhibits negligible net movement
with low volatility and compressed range.

### BTC_CHOPPY
BTC exhibits high volatility
with no sustained directional trend.

### BTC_WEAK_UPTREND
BTC trends upward with moderate strength,
without clear capital dominance over ALTs.

### BTC_STRONG_WITH_DOMINANCE
BTC trends strongly upward and
outperforms the majority of ALTs,
indicating capital concentration in BTC.

---


## Label Precedence & BTC_FLAT Reachability

Layer 2.5 classification logic enforces a strict precedence order to resolve ambiguity:

1.  **Directional Regimes (Top Priority)**: If the price slope indicates a significant trend (positive or negative), the window is classified as `BTC_FALLING`, `BTC_WEAK_UPTREND`, or `BTC_STRONG_WITH_DOMINANCE`.
2.  **Volatility Regimes (Secondary)**: If no significant directional trend exists (slope ≈ 0), the classification depends on volatility (ATR).
    *   **High Volatility**: Classified as `BTC_CHOPPY`.
    *   **Low Volatility**: Classified as `BTC_FLAT`.

**Note on BTC_FLAT**:
True "Flat" regimes in Bitcoin are historically rare. `BTC_FLAT` is only emitted when *both* price direction is negligible AND volatility is extremely low. In most non-trending periods, Bitcoin exhibits sufficient noise to be classified as `BTC_CHOPPY`. This is intended behavior to reflect the asset's naturally volatile character.

## Determinism & Safety

- Classification MUST be deterministic
- Identical inputs MUST produce identical labels
- No probabilistic or learned logic is permitted

---

## Output Contract

Layer 2.5 emits ONLY the following downstream signal:

btc_environment_label

All downstream layers MUST treat this label
as the single source of BTC context truth.

---

End of Layer 2.5 Environment Definition
