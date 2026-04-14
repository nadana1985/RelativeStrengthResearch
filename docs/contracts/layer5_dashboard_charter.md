# Layer 5 — Dashboard Charter

**Status**: ACTIVE
**Version**: 1.0 (Constitutional Amendment 2026-02-18)
**Classification**: Terminal Visualization & Aggregation Layer

## 1. Purpose
Layer 5 is the final presentation layer of the system. Its sole purpose is to aggregate, normalize, and visualize data produced by upstream layers (L2, L2.6, L2.7, L4A, L4B) for human consumption via the Dashboard.

## 2. Core Responsibilities
- **Aggregation**: Collects metrics and structural states from all upstream layers.
- **Normalization**: Ensures all scores are strictly comparable (0-100 scale) for cross-sectional ranking.
- **Visualization**: Renders the "Dominance" composite percentile and related metadata.
- **UX Enforcer**: strictly enforces the "No Prediction / No Advice" mandate in the user interface.

## 3. Constraints (The "Terminal" Rule)
- **No New Math**: Layer 5 must NOT invent new metrics or signals. It only aggregates existing ones.
- **No Feedback Loops**: Layer 5 outputs (dashboard states) must NEVER be consumed by lower layers (L2, L2.6, L2.7).
- **Read-Only**: Layer 5 is a read-only view of the system state.

## 4. Input Dependencies
- **Layer 2**: OHLCV data.
- **Layer 2.6**: Structural Regime State.
- **Layer 2.7**: Metric Scores (BADM, BDDM, BLE, BCE).
- **Layer 4A**: Anti-Beta / Relative Strength Scores.
- **Layer 4B**: CTLE Scores & Dominance Ratios.

## 5. Output
- **Dashboard UI**: The interactive web interface.
- **Dominance Percentile**: A composite 0-100 percentile rank derived strictly from L2.7 and L4 inputs.
- **Provisional Data**: The dashboard must visually distinguish provisional structural data (last 3 structural weeks) from historical confirmed data to prevent false confidence.
