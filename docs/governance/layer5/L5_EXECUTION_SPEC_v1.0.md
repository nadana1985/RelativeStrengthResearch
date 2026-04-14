# L5_EXECUTION_SPEC_v1.0

Layer: FINAL_RANKING_L5

---

## 0. PURPOSE
This document defines the strict execution specifications for Layer 5 to prevent logic drift and ensure determinism.

## 1. INPUT DEFINITIONS

### L2.6 Structural State
- Path: `data/derived/layer2_6/*_structural_weekly.parquet`
- Key Columns: `date`, `symbol`, `structural_state`, `slope` (used for momentum)

### L2.7 Quality Metrics
- Path: `data/derived/layer2_7/*_quality_weekly.parquet`
- Key Columns: `date`, `symbol`, `quality_score`

### L4B CTLE Results
- Path: `data/derived/layer5_ctle/results.parquet`
- Key Columns: `date`, `symbol`, `ctle_percentile_rank`

---

## 2. COMPOSITE LOGIC

### Structural Mapping
States must be mapped to discrete values:
- `BULL_ACCELERATION`, `BULL_DISTRIBUTION` -> 3
- `BOOTSTRAP`, `BEAR_RECOVERY` -> 2
- `BEAR_ACCELERATION` -> 1

### Tie-Breaking (Structural Rank)
To avoid ranking collapse, structural rank must be assigned based on a deterministic sort order:
1. `mapped_state_value` (DESC)
2. `slope` (DESC)
3. `symbol` (ASC)

The rank $r_i$ is assigned based on the position in this sorted list (1 = best).
The component score is then calculated as:
`structural_rank = ((N - position) / N) * 100`
(where position is 0-indexed).
This ensures identical slopes are resolved by symbol ordering.

### Weighted Composite Score
`score = 0.4 * quality_score + 0.35 * ctle_percentile_rank + 0.25 * structural_rank`

### Final Dominance Percentile
For each date:
`dominance_percentile = count(scores < score_i) / N * 100`

---

## 3. ARTIFACT CONTRACT

### Output Path
`data/derived/layer5/universe_dominance_weekly.parquet`

### Deterministic Ordering
1. `df.sort_values(["date", "symbol"], ascending=[True, True])`
2. `df.reset_index(drop=True)`

### Fixed Schema (Order Sensitive)
1. `ctle_percentile_rank`
2. `date`
3. `dominance_percentile`
4. `quality_score`
5. `structural_rank`
6. `symbol`

---

## 4. DETERMINISM ENFORCEMENT
- No `pandas.rank()` without `method='min'` or explicit deterministic handling.
- Deterministic Percentile: `count(values < x) / N * 100`.
- Use `float64` for all numeric outputs.
- No `NaN` values allowed.

---

## 5. SIDECAR METADATA
Mandatory file: `artifact__{sha256}.meta.json`
Required fields:
- `artifact_sha256`
- `constitution_version`
- `freeze_timestamp`
- `upstream_artifact_hashes` (L2.6, L2.7, L4B)
- `code_identity_hash`
- `environment_hash`

END OF L5_EXECUTION_SPEC_v1.0
