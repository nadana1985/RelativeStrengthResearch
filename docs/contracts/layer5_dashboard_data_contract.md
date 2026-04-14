# Data Source Contract

The dashboard must load:

data/derived/layer5_dominance/universe_dominance_weekly.parquet

And must:

1. Validate sidecar hash before rendering.
2. Reject corrupted artifact.
3. Never recompute dominance.
4. Never access raw JSON.
5. Never modify artifact.

Data must use MultiIndex (date, symbol).
