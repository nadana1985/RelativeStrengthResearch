# Layer 2R — Relative Response Magnitude
Authoritative Metric Contract

## 1. Purpose

Layer 2R measures **how strongly an altcoin reacts** to a Bitcoin price movement,
*relative to the altcoin’s own historical behavior*.

This layer answers only one question:

> “How big was the ALT’s reaction?”

It does NOT answer:
- whether the reaction is good or bad
- whether the ALT should be bought or sold
- whether the move will continue

Magnitude only. No direction. No advice.

---

## 2. Metric Definition

Relative Response Magnitude (R2M) is a **dimensionless scalar** that represents
the size of an ALT’s price response to a BTC move window,
normalized against the ALT’s own historical response distribution.

---

## 3. Inputs

Required inputs:
- ALT OHLCV (closed candles only)
- BTC OHLCV (closed candles only)
- Predefined BTC move window (see L2R_window_spec.md)
- Predefined ALT response window (see L2R_window_spec.md)

Forbidden inputs:
- Future candles
- Other assets
- Signals, indicators, or forecasts

---

## 4. Output

Output is a **single numeric value per ALT per BTC event**.

Properties:
- Directionless (absolute magnitude only)
- Comparable across time for the same ALT
- Comparable across ALTs only in relative sense

---

## 5. Invariants (Non-Negotiable)

- Metric is **descriptive, not prescriptive**
- Metric is **ALT-local**
- Metric uses **closed historical data only**
- Metric implies **no action, timing, or bias**
- Metric cannot be thresholded into signals

If any of the above is violated, the implementation is invalid.

---

## 6. Explicit Non-Goals

Layer 2R does NOT:
- predict continuation
- detect breakouts
- rank “best” ALTs
- generate alerts
- optimize entries or exits

---

## 7. Ownership

This contract defines meaning.
Implementation must conform exactly.
