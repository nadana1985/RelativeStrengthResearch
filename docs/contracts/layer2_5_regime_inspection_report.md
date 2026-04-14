# Layer 2.5 Regime Inspection Report

## 1. Source Location & Drivers

- **Logic File**: `src/layer2_5/segmentation.py`
- **Driver Functions**: `classify_candle_sequence`, `classify_window`
- **Dependencies**: `src/layer2_5/compute.py` (Driver script)

## 2. Regime Definition Logic

The regime classification is **hierarchical** and primarily **return-based**, with volatility acting as a secondary classifier for neutral return zones.

### Classification Hierarchy (Priority Order)

1.  **BTC_FALLING**
    -   **Condition**: `Average Daily Return < -0.1%` (-0.001)
    -   **Purely Directional**: Yes, ignores volatility.

2.  **BTC_STRONG_WITH_DOMINANCE**
    -   **Condition**: `Average Daily Return > +0.4%` (0.004)
    -   **Interpretation**: Strong uptrend assumed to drain liquidity from alts (Dominance).

3.  **BTC_WEAK_UPTREND**
    -   **Condition**: `Average Daily Return > +0.1%` (0.001)
    -   **Interpretation**: Mild positive drift.

4.  **BTC_CHOPPY** (High Volatility Neutral)
    -   **Condition**: `Normalized ATR (14) > 3.5%` (0.035)
    -   **Context**: Only reachable if return is between -0.1% and +0.1%.

5.  **BTC_FLAT** (Low Volatility Neutral)
    -   **Condition**: `Normalized ATR (14) < 1.5%` (0.015)
    -   **Context**: Only reachable if return is between -0.1% and +0.1%.

6.  **BTC_CHOPPY** (Default)
    -   **Condition**: Fallback for neutral returns with normal volatility (1.5% - 3.5%).

### Key Findings
-   **No CHOPPY_FALLING**: The label `BTC_CHOPPY_FALLING` does **not exist** in the codebase.
-   **No Slope**: Logic uses `Average Daily Return` over the window, which proxies slope but is mathematically distinct from linear regression slope.
-   **No Hysteresis**: Classification is stateless. It flips instantly if a threshold is crossed by even a fraction.

## 3. Transition Rules & Instability

-   **Statefulness**: None. Each window is classified independently.
-   **Smoothing**: None.
-   **Minimum Duration**: None enforced.

### Instability Metrics
-   **Single-Day Segments**: **385** (Very High).
-   **Micro-Regime Noise**:
    -   `BTC_CHOPPY` avg length: **1.8 days**.
    -   `BTC_WEAK_UPTREND` avg length: **2.0 days**.
    -   `BTC_FALLING` interruptions by `BTC_CHOPPY`: **62** instances of typically 1-2 day chop breaking a downtrend.

## 4. Derived Time Series Statistics

| Regime | Count | Avg Length (Days) | Min | Max |
| :--- | :--- | :--- | :--- | :--- |
| **BTC_STRONG_WITH_DOMINANCE** | 145 | 6.7 | 1.0 | 42.0 |
| **BTC_WEAK_UPTREND** | 253 | 2.0 | 1.0 | 14.0 |
| **BTC_CHOPPY** | 219 | 1.8 | 1.0 | 9.0 |
| **BTC_FALLING** | 182 | 6.7 | 1.0 | 36.0 |

## 5. Structural Validation for CTLE

1.  **Alignment with Market Phases**:
    -   The lack of hysteresis creates excessive noise.
    -   `BTC_WEAK_UPTREND` is too sensitive (limit 0.1%), likely capturing random noise in sideways markets as "Uptrend".
    -   `BTC_FALLING` relies on a strict threshold (-0.1%), causing it to break immediately upon a single neutral day.

2.  **Relief Rallies**:
    -   Small bounces > 0.1% inside a downtrend will label as `BTC_WEAK_UPTREND` instantly, fragmenting the stress view.

3.  **CTLE Stability**:
    -   **Unstable under current logic.**
    -   Anchoring CTLE to raw `BTC_FALLING` would reset the anchor 385 times (on single day flips) or fracture major crash events into 5-6 separate anchors due to 1-day `BTC_CHOPPY` interruptions.

## 6. Segment Merge Simulation (CTLE Stress Test)

Merging `BTC_FALLING` + `BTC_CHOPPY` (Stress/Neutral-Negative):
-   **Merged Stress Segments**: 174
-   **Avg Length**: 9.2 days (vs 6.7 unmerged)
-   **Max Length**: 37.0 days
-   **Observation**: Merging creates significantly more coherent "Stress Epochs" suitable for CTLE anchoring.

## 7. Recommendations (Inspection Only)

1.  **Refine Logic**: The engine is **unstable** for structural anchoring.
    -   Needs smoothed returns or hysteresis to prevent single-day flips.
    -   Needs a "continuation" rule (e.g., cannot exit FALLING unless > +0.X% for N days).
2.  **CTLE Strategy**: Do **not** use raw regimes. Use the merged definition (`FALLING` OR `CHOPPY`) or implement a "Stress State" overlay that requires confirmation to exit.
