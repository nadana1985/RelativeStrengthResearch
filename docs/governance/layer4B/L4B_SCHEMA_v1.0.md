# L4B_SCHEMA_v1.0

## 1. SCHEMA DEFINITION
Columns:
- `date` (`datetime64[ns]`)
- `asset_id` (string)
- `ctle_score` (`float64`)
- `ctle_rank` (`int64`)
- `ctle_percentile` (`float64`)

## 2. DATA TYPE CONSTRAINTS
- No NaN values permitted.
- `float64` strictly used for `ctle_score` and `ctle_percentile`.
- `int64` strictly used for `ctle_rank`.
- String type strictly used for `asset_id`.
