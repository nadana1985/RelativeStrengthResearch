# UX Render Specification — Visualization Standards

## 1. Purpose

This document defines the **visualization standards for rendering Layer-5 ranking artifacts in the UX layer**.

The objective is to ensure:

* consistent visualization across dashboards
* faithful representation of pipeline outputs
* deterministic interpretation of ranking metrics
* standardized visual encoding

The UX layer is strictly a **visualization interface** and must not modify or recompute the data provided by the pipeline.

---

# 2. Data Source

All visualizations must be generated exclusively from the **Layer-5 artifact dataset** resolved via the authoritative **SIAP Snapshot**.

Authoritative dataset location:

```id="source01"
data/derived/layer5/final_ranking__{sha256}.parquet
```

No visualization may reference upstream artifacts or bypass sidecar validation.

---

# 10. Symbol Labeling

Symbols must appear exactly as defined in the dataset.

Symbol formatting rules:

* uppercase
* no prefixes
* no suffixes
* discovery of available symbols must be dynamic from the artifact

---

# 11. Time Axis Rules

The time axis represents evaluation timestamps provided in the dataset.

Charts must:

* display ticks for each available evaluation timestamp
* avoid daily or linear interpolation between discrete evaluation steps
* preserve `int64` (UTC ms) numeric fidelity until the rendering stage

---

# 12. Dataset Size Handling

The UX must not assume fixed dataset dimensions. Symbol counts, evaluation frequencies, and total row counts must be determined dynamically from the loaded Layer-5 artifact.

Rendering constraints:

```id="size02"
limit simultaneous chart symbols to avoid visual clutter
paginate large tables for performance
```

---

# 17. Determinism Preservation

The UX layer must maintain the deterministic boundary:

```id="determinism01"
Pipeline → produces research results (Governed)
UX → visualizes research results (Isolated)
```

The UX must not introduce:

```id="determinism02"
new ranking metrics
modified percentile values
derived trading signals or recommendations
```

---

# 18. Governance Compliance

This rendering specification operates under the governance authority of:

* `contracts/ux_data_contract.md`
* `UX_DATA_PIPELINE.md`
* `SYSTEM_INVARIANTS_v1.5`

Any modification to rendering rules that impacts metric interpretation requires governance review.

---

# End of UX Render Specification
