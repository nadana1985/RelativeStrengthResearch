# UX Query Specification — Layer 5 Data Access

## 1. Purpose

This document defines the **allowed query patterns and data access rules for the UX layer**.

The UX layer is responsible only for **visualization and exploration of Layer-5 outputs**.
It must not introduce any computation that alters ranking logic or modifies pipeline artifacts.

The objective of this specification is to:

* ensure deterministic data access
* prevent unauthorized access to internal pipeline layers
* define standardized UX query patterns
* maintain consistent UI behavior across dashboards

---

# 2. Authoritative Data Source

All UX queries must operate exclusively on the **Layer-5 artifact dataset** resolved via the authoritative **SIAP Snapshot**.

Dataset location:

```id="y9on21"
data/derived/layer5/final_ranking__{sha256}.parquet
```

The UX must treat this dataset as **read-only** and verify it against its **JSON sidecar** (`artifact__{hash}.meta`) before query execution.

---

# 3. Dataset Schema Reference

The dataset contains the following fields:

| Field                  | Type   | Description                     |
| ---------------------- | ------ | ------------------------------- |
| `date`                 | int64  | Evaluation timestamp (UTC ms)    |
| `symbol`               | string | Asset ticker                    |
| `quality_score`        | float  | Composite quality metric        |
| `dominance_percentile` | float  | Cross-asset strength percentile |
| `ctle_percentile_rank` | float  | CTLE continuation percentile    |
| `structural_rank`      | float  | Structural regime percentile    |

All UX queries must operate within this schema.

---

# 4. Query Categories

The UX layer supports four query categories.

```id="znuksh"
Leaderboard Queries
Asset History Queries
Cross-Section Queries
Heatmap Queries
```

---

# 5. Leaderboard Queries

Leaderboard queries display **top performing assets for a given timestamp**.

Example query:

```id="0zbfy2"
SELECT symbol, dominance_percentile, quality_score
WHERE date = {target_timestamp}
ORDER BY dominance_percentile DESC
```

Expected UX usage:

* Top-tier strongest assets
* Leaderboard snapshots
* Sector strength ranking

Constraints:

```id="ti8t5j"
Must use dominance_percentile as primary ranking metric
Must filter on a single timestamp
```

---

# 10. Query Restrictions

The UX layer must follow strict query limitations.

Forbidden operations:

```id="uvg0ne"
joining Layer-5 with upstream layers (L1-L4B)
mutating ranking values
writing to artifact storage
triggering pipeline execution
```

The UX must never access internal directories:

```id="odl6dq"
data/raw/
data/derived/layer2/
data/derived/layer2_6/
data/derived/layer2_7/
data/derived/layer4/
```

---

# 11. Time Handling Rules

The UX must treat the `date` column as:

```id="8f6kw3"
int64 (UTC milliseconds)
```

Evaluation intervals are determined by the pipeline schedule and must be discovered from the dataset.

Charts should display discrete steps for each timestamp without artificial interpolation.

---

# 12. Symbol Universe

Symbols available in the dataset correspond to the governed universe.

The UX must not assume a fixed universe size or specific symbol list. All universe properties must be dynamically discovered from the loaded Layer-5 artifact at runtime.

---

# 14. Artifact Version Handling

The UX must:

```id="90gplb"
resolve authoritative artifact via active SIAP snapshot
invalidate cached queries when the governed hash changes
```

---

# 15. Determinism Compliance

To preserve deterministic system behavior:

```id="z9g2y0"
UX must not compute new ranking metrics
UX must not alter percentile values
UX must reflect artifact data exactly
```

All visualizations must display the **exact numeric values stored in artifacts**.

---

# 16. Governance Enforcement

The UX layer operates under the governance boundary:

```id="zhybly"
Pipeline → produces research results (Governed)
UX → visualizes research results (Isolated)
```

---

# End of UX Query Specification
