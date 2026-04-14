# UX Query Engine Specification — Governed Dataset Access Layer

## 1. Purpose

This document defines the **query engine responsible for accessing the validated Layer-5 dataset within the UX layer**.

The query engine provides a **deterministic, read-only interface** for retrieving slices of the Layer-5 research artifact.

It exists to:

* standardize how dashboards retrieve data
* prevent UI components from implementing ad-hoc queries
* enforce governance boundaries
* maintain deterministic visualization behavior

The query engine **does not perform research computation**.

---

# 2. System Position

The query engine sits directly above the **UX Data Loader**.

System flow:

```text
Pipeline Layers (L1–L5)
        ↓
Layer-5 Artifact
        ↓
SIAP Snapshot
        ↓
UX Data Loader
        ↓
UX Query Engine
        ↓
Visualization Engine
        ↓
Dashboard
```

The query engine **only operates on the dataset returned by `load_governed_dataset()`**.

It must never attempt artifact discovery or validation.

---

# 3. Input Dataset

The query engine receives the dataset:

```python
dataset = load_governed_dataset()
```

This dataset is:

* governance-validated
* read-only
* immutable
* derived from the Layer-5 artifact

Dataset schema:

| Field                | Type   | Description                             |
| -------------------- | ------ | --------------------------------------- |
| date                 | int64  | evaluation timestamp (UTC milliseconds) |
| symbol               | string | asset ticker                            |
| quality_score        | float  | structural regime quality               |
| dominance_percentile | float  | cross-asset strength percentile         |
| ctle_percentile_rank | float  | CTLE continuation percentile            |
| structural_rank      | float  | structural regime percentile            |

The query engine must not alter these values.

---

# 4. Determinism Rules

To preserve deterministic behavior, the query engine must enforce the following rules.

Allowed operations:

```
dataset filtering
dataset sorting
dataset slicing
aggregation for display
```

Forbidden operations:

```
recomputing rankings
deriving new metrics
altering dataset values
joining with upstream layers
triggering pipeline execution
```

The query engine must treat the dataset as **immutable research output**.

---

# 5. Query Categories

The query engine implements standardized queries defined in `UX_QUERY_SPEC.md`.

Supported categories:

```
Leaderboard Queries
Asset History Queries
Cross-Section Queries
Heatmap Queries
```

Each category corresponds to a specific visualization use case.

---

# 6. Canonical Query Functions

The query engine must expose the following functions.

---

## 6.1 Leaderboard Query

Returns strongest assets for a specific timestamp.

Function:

```python
get_leaderboard(timestamp, limit=None)
```

Behavior:

```
filter dataset where date == timestamp
sort by dominance_percentile descending
return ordered results
```

Optional limit may restrict the number of rows.

Use case:

* Top asset leaderboard
* strongest market participants
* regime leadership analysis

---

## 6.2 Asset History Query

Returns a time-series view of a single asset.

Function:

```python
get_asset_history(symbol)
```

Behavior:

```
filter dataset where symbol == target symbol
sort by date ascending
return full time series
```

Fields returned:

```
date
quality_score
dominance_percentile
ctle_percentile_rank
structural_rank
```

Use case:

* regime history visualization
* asset trend diagnostics

---

## 6.3 Cross-Section Query

Returns all assets for a specific timestamp.

Function:

```python
get_cross_section(timestamp)
```

Behavior:

```
filter dataset where date == timestamp
return all symbols for that timestamp
```

Use case:

* universe distribution analysis
* percentile distribution charts

---

## 6.4 Heatmap Query

Returns a symbol × time matrix.

Function:

```python
get_heatmap(symbols=None, start_date=None, end_date=None)
```

Behavior:

```
filter dataset by optional symbol list
filter dataset by date range
return dataset pivotable to symbol × date matrix
```

Use case:

* cross-asset strength heatmaps
* regime rotation analysis

---

# 7. Dataset Discovery Utilities

The query engine may provide helper functions to discover dataset properties.

---

## 7.1 Available Symbols

Function:

```python
get_available_symbols()
```

Behavior:

```
return sorted list of unique symbols
```

---

## 7.2 Available Timestamps

Function:

```python
get_available_dates()
```

Behavior:

```
return sorted list of unique timestamps
```

These utilities allow the UI to dynamically discover the dataset structure.

---

# 8. Query Engine Architecture

The query engine should be implemented as a lightweight wrapper around the dataset.

Example structure:

```python
class QueryEngine:

    def __init__(self, dataset):
        self.dataset = dataset

    def get_leaderboard(self, timestamp, limit=None):
        ...

    def get_asset_history(self, symbol):
        ...

    def get_cross_section(self, timestamp):
        ...

    def get_heatmap(self, symbols=None, start_date=None, end_date=None):
        ...
```

The dataset must be treated as read-only.

---

# 9. Performance Strategy

The Layer-5 dataset is designed for **in-memory analytics**.

Recommended approach:

```
load dataset once
reuse dataset across queries
avoid repeated disk reads
```

Typical workflow:

```
dataset = load_governed_dataset()
query_engine = QueryEngine(dataset)
```

Visualization components should reuse the same query engine instance.

---

# 10. Cache Behavior

Caching is permitted for performance but must follow governance constraints.

Cache keys should include:

```
artifact_hash
query parameters
```

Cache must invalidate when:

```
artifact hash changes
active snapshot changes
```

Cached data must never be persisted across artifact versions.

---

# 11. Error Handling

The query engine must handle the following scenarios.

### Invalid Timestamp

Return empty dataset or controlled error.

```
"No records exist for the specified timestamp."
```

### Unknown Symbol

```
"Symbol not found in Layer-5 artifact."
```

### Query Range Empty

Return empty result set.

The query engine must never attempt to **repair dataset errors**.

---

# 12. Governance Boundary Enforcement

The query engine must never access upstream datasets.

Forbidden directories:

```
data/raw_production/
data/derived/layer2/
data/derived/layer2_6/
data/derived/layer2_7/
data/derived/layer4/
```

The query engine may operate **only on the validated Layer-5 dataset**.

---

# 13. Deterministic Visualization Principle

The query engine ensures that all visualizations represent **exact artifact values**.

It guarantees that:

```
dashboard outputs are reproducible
no additional computation alters research results
visualizations reflect the artifact exactly
```

---

# 14. Relationship to Other UX Documents

This specification works together with:

```
UX_DATA_LOADER_SPEC.md
UX_ARCHITECTURE.md
UX_DATA_PIPELINE.md
UX_QUERY_SPEC.md
ux_data_contract.md
```

Each document governs a different layer of the UX system.

---

# 15. System Boundary

The query engine enforces the final research boundary:

```
Pipeline → produces research artifacts (Governed)
UX Loader → validates artifacts
Query Engine → exposes artifact data
Visualization → renders results
```

The query engine must never modify or recompute pipeline outputs.

---

# End of UX Query Engine Specification
