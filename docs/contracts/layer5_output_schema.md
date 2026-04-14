# Layer 5 – Output Schema

Index:
  MultiIndex (date, symbol)

Required Columns:

- regime: string
- dominance_score: float (0–100)
- structural_rank: int
- universe_size: int

Percentile Components:

- pct_strength_score
- pct_exhaustion_score
- pct_breakout_efficiency
- pct_continuation_score
- pct_compression_score
- pct_counter_trend_pressure

Optional:

- pct_window_rs
- dominance_flag (string classification)

Constraints:

- dominance_score ∈ [0, 100]
- All percentiles ∈ [0, 100]
- Ranking deterministic
- No null dominance_score
- universe_size reflects per-date asset count
