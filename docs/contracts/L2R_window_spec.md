# Layer 2R — Window Specification

## 1. Why Windows Matter

To measure reaction, we must clearly separate:
- when BTC moves
- when ALT responds

These windows are **fixed and predefined**.

---

## 2. BTC Move Window

## 2. BTC Move Window

The BTC move window defines the period during which BTC’s movement is measured.

Properties:
- **Fixed duration: 1 Day (1D)**
- Closed candles only (Daily Clear close)
- Measurement: absolute BTC return over the 1D window
- Same window applied to all ALTs

BTC move magnitude is used only as a **reference event**, not scaled into ALT output.

---

## 3. ALT Response Window

The ALT response window defines the period following the BTC move
during which the ALT’s reaction is measured.

Properties:
- **Fixed duration: 1 Day (1D)**
- Begins immediately after BTC window closes (Next Daily Candle)
- Uses only ALT data

---

## 4. Window Rules

- Windows must not overlap future data
- Windows must not adapt dynamically
- Windows must not depend on volatility
- Windows must be deterministic

---

## 5. Prohibited Behavior

- Stretching windows to “capture” moves
- Using peak-to-peak across flexible ranges
- Adjusting windows per asset

If windows adapt, the metric leaks signal.
