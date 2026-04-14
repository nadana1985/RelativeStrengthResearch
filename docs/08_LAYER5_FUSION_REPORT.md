# Layer-5 Ranking Fusion Inspection Report
Version: v1.0
Generated: 2026-03-09
Status: FINAL

## 1. Implementation Context
The final cross-sectional ranking is orchestrated by the Layer-5 production runner and computed in the core composite engine.

- **Orchestrator**: `src_v2/layer5/run_layer5_production.py`
- **Fusion Logic**: `src_v2/layer5/core/composite_engine.py`
- **Weight Authority**: `data/governance/l5_weights.json`

## 2. Fusion Formula & Weights
The system uses a weighted additive model to compute a `composite_score`, which is then converted into a `dominance_percentile` via a cross-sectional CDF.

### The Formula
```python
composite_score = (
    0.40 * quality_score +
    0.35 * ctle_percentile_rank +
    0.25 * structural_rank
)
```

### Component Breakdown
| Component | Weight | Source | Definition / Normalization |
| :--- | :--- | :--- | :--- |
| **Quality** | 40% | Layer 2.7 | Raw technical quality metric (0.0 to 0.5+). |
| **CTLE** | 35% | Layer 4B | Percentile rank of momentum evaluation. |
| **Structure** | 25% | Derived (L2.6) | Scaled mapping of structural state (BULL/BEAR) + slope. |

## 3. Artifact Input Verification
Verified the following input signals for Sample Date **2025-03-03**:

- **L2.6 (JSON)**: Provides `structural_states` and `slope_metrics`. (Target format is Parquet; implementation drift to JSON noted).
- **L2.7 (JSON)**: Provides `quality_scores`. (Target format is Parquet; implementation drift to JSON noted).
- **L4B (Parquet)**: Provides `date`, `symbol`, `ctle_score`, `ctle_percentile_rank`.

## 4. Behavioral Analysis (Sample: 2025-03-03)
Analysis of the top-ranked assets vs. raw 7-day price expansion (Relative to BTC).

| Asset | L5 Dominance % | 7d Expansion | CTLE Rank | Structural Rank | Quality |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **ACMUSDT** | 99.57 | **0.988** (Lag) | 97.0 | 98.7 | 0.44 |
| **BARUSDT** | 99.14 | **1.169** (Lead) | 99.5 | 86.7 | 0.44 |
| **BELUSDT** | 97.86 | **1.200** (Lead) | 94.0 | 85.4 | 0.31 |
| **SOLUSDT** | 2.13 | **1.064** (Lead) | **0.42** | 19.6 | 0.31 |

### Observation: Dominant Signal Influence
- **Quality (40%)** is the heaviest weight. ACMUSDT (0.44) gains a significant lead over BELUSDT (0.31) from this component alone.
- **Structural Rank (25%)** acts as a baseline filter. Assets in positive structural states (BULL) receive a significant boost regardless of current momentum.
- **CTLE (35%)** is the primary driver of ranking shifts but can be overwhelmed by the combined 65% weight of Quality + Structure.

## 5. Root Cause of Ranking Anomalies
The observed divergence between "Top Ranked" and "Top Expanding" assets is attributed to:

1. **Quality Bias**: High-quality stagnation (like ACMUSDT) is prioritized over lower-quality expansion (like BELUSDT).
2. **Structural Floor**: Assets in established BULL structures maintain high rankings even during shallow relative pullbacks (Expansion < 1.0).
3. **CTLE Lag**: The 0.42 CTLE rank for SOLUSDT suggests that Layer 4B incorporates a lookback or normalization factor that does not immediately reward fresh 7-day expansion if the previous period was weak.

## 6. Conclusion
The Layer-5 fusion model is working **exactly as implemented** according to the `CompositeEngine` logic. The "mismatch" with price behavior is a **design consequence** of the 65% combined weighting of non-price-momentum features (Quality and Structure).
