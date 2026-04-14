# Layer 5 – Composite Metric Contract (L5_SCHEMA_v2.0)

## 1. Inputs

Mandatory:

- Layer 2.6 regime
- Layer 2.7 metrics
- Layer 4B (CTLE v2) event fields

Optional:

- Layer 4 window RS metrics

## 2. Percentile Ranking Rules

For each date:

1. Group by date.
2. Rank each metric across symbols.
3. Use deterministic percentile rank.
4. Stable tie handling (method='min').

No cross-date ranking permitted.

## 3. Regime-Aware Weighting

Weights must be deterministic and regime-dependent.

Example:

If BULL_ACCELERATION:
    w_strength = high
    w_continuation = high
    w_ctle = moderate

If BEAR_ACCELERATION:
    w_ctle = high
    w_compression = moderate

Weights must sum to 1.

No dynamic optimization allowed.

## 4. Composite Formula

dominance_percentile =
    Σ (weight_i * pct_metric_i)

Score must be clipped to [0, 100].

