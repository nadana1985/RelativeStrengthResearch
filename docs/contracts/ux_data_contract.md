# UX Data Contract — Layer 5 Visualization Interface

## 1. Purpose

This document defines the **data contract governing how the UX layer accesses and visualizes the outputs of the deterministic research pipeline**.

The UX layer is strictly a **read-only visualization consumer** of pipeline artifacts.
It must not modify artifacts, recompute metrics, or bypass governance rules.

The objective of this contract is to:

* preserve deterministic integrity
* prevent UI logic from altering research outputs
* ensure consistent rendering of ranking data
* guarantee reproducible visualizations

---

# 2. Authoritative Data Source

The UX layer may only consume the **Layer-5 artifact** resolved via the authoritative governance registry and SIAP snapshot.

Authoritative dataset location:

```
data/derived/layer5/final_ranking__{sha256}.parquet
```

Every artifact must have a corresponding JSON sidecar:

```
data/derived/layer5/artifact__{sha256}.meta
```

The UX layer **must not access upstream layers directly**.

---

# 3. Allowed Data Fields

The Layer-5 dataset contains the following columns.

| Field                  | Type   | Description                              |
| ---------------------- | ------ | ---------------------------------------- |
| `date`                 | int64  | Evaluation timestamp (UTC milliseconds)   |
| `symbol`               | string | Asset ticker identifier                  |
| `quality_score`        | float  | Composite regime quality score           |
| `dominance_percentile` | float  | Relative strength percentile vs universe |
| `ctle_percentile_rank` | float  | CTLE divergence percentile               |
| `structural_rank`      | float  | Structural regime strength percentile    |

---

# 4. Data Semantics

## date

Represents the **evaluation timestamp** of the pipeline.

Format: **int64 (UTC milliseconds)**.

The UX must treat this field as the **primary time axis**. Frontend visualization may convert this to a human-readable format for display.

---

## symbol

Represents the asset identifier.

Symbols correspond to the governed universe defined in the current `universe_snapshot.json` and present in the Layer-5 artifact.

---

## quality_score

Represents the composite quality of an asset's structural regime.

Higher values indicate:

* stronger structural behavior
* better trend persistence
* cleaner price movement

---

## dominance_percentile

Represents cross-asset strength ranking.

Range: **0–100** (where 100 is strongest).

This metric forms the **primary leaderboard ranking**.

---

## ctle_percentile_rank

Represents the **CTLE divergence signal percentile**.

Range: **0–100**.

Higher values indicate stronger trend continuation.

---

## structural_rank

Represents the structural strength percentile derived from Layer-2.6.

Range: **0–100**.

---

# 5. Dataset Structure

The dataset is structured as a **cross-sectional panel**.

Each row represents:

```
(symbol, date)
```

---

# 6. Dataset Shape Expectations

The UX layer must not assume a fixed symbol count or evaluation frequency. The dataset shape is determined by the governing `universe_snapshot.json` and the pipeline execution history.

---

# 7. UX Access Rules

The UX layer may perform the following operations:

Allowed:

```
read Layer-5 dataset (authorized)
filter by symbol
filter by date
rank assets by percentile
render charts
```

Not allowed:

```
write to artifacts
modify ranking logic
recompute metrics
alter dataset values
```

The UX layer must treat the dataset as **immutable**.

---

# 8. Forbidden Data Sources

The UX layer must **not access any other pipeline artifacts**.

Forbidden sources include:

```
data/raw_production/
data/derived/layer2/
data/derived/layer2_6/
data/derived/layer2_7/
data/derived/layer4/
```

All upstream artifacts are **internal computation layers**.

---

# 9. Query Constraints

The UX may only perform **read-only queries** on the Layer-5 dataset.

Queries must be performed in-memory or via a read-only engine after artifact verification.

---

# 10. Visualization Constraints

UX visualizations must **directly reflect artifact values**.

The UI must not:

```
recalculate rankings
derive new metrics
modify percentile scales
```

The visualization layer must preserve **numeric fidelity** of the dataset.

---

# 11. Determinism Preservation

To maintain deterministic system behavior:

```
UX must never modify pipeline artifacts.
UX must never trigger pipeline recomputation.
UX must not cache artifacts across pipeline versions.
UX must resolve artifacts via the SIAP snapshot.
```

Each UI session must read the **authoritative artifact version**.

---

# 12. Artifact Integrity and Validation

Before loading a Layer-5 artifact, the UX layer must:

1. Locate the JSON sidecar: `artifact__{sha256}.meta`
2. Verify `artifact_sha256` matches the filename hash.
3. Assert `audit_validated == true`.
4. Verify `schema_version` is supported by the UX layer.
5. Recompute and verify SHA256: `assert hash_sha256(artifact_path) == artifact_sha256`.
6. Verify cryptographic integrity of the parquet file.

Artifacts failing validation must be rejected and must not be visualized.

---

# 13. Governance Enforcement

This contract enforces the boundary:

```
Pipeline = computation (governed)
UX = visualization (isolated)
```

Violating this boundary breaks deterministic guarantees.

---

# 14. Future Extensions

Additional visualization metrics may be introduced in future pipeline versions.

However:

```
New fields must be documented in this contract
before being consumed by the UX layer.
```

---

# 15. Contract Authority

This document is governed by the system constitution and artifact contracts.

Any modification must follow governance procedures defined in:

```
SYSTEM_INVARIANTS
GOVERNANCE_REGISTRY
ARTIFACT_CONTRACTS
```

---

# End of UX Data Contract
