# UX Architecture — Governed Visualization Layer

## 1. Purpose

This document defines the **architecture of the UX layer that visualizes outputs from the deterministic research pipeline**.

The UX layer is designed to:

* visualize Layer-5 research artifacts
* preserve deterministic pipeline guarantees
* enforce governance boundaries
* provide reproducible dashboards for analysis

The UX layer **must never influence pipeline computation**.

---

# 2. System Boundary

The system architecture separates **computation** from **visualization**.

```text
Pipeline Layers
────────────────────────
L1  Raw Data Ingestion
L2  Relative Strength
L2.6 Structural State
L2.7 Regime Metrics
L4B CTLE Divergence
L5  Composite Ranking
────────────────────────
           ↓
       Layer-5 Artifact
           ↓
        UX Layer
           ↓
      Visualization
```

The UX layer only reads the **Layer-5 artifact dataset**.

---

# 3. Authoritative Data Source

All UX visualizations must load data from the **Layer-5 artifact** resolved via the authoritative **SIAP Snapshot**.

Authoritative dataset location:

```
data/derived/layer5/final_ranking__{sha256}.parquet
```

Every artifact must be validated against its JSON sidecar:

```
data/derived/layer5/artifact__{sha256}.meta
```

The UX must treat this dataset as **immutable** and **read-only**.

---

# 4. UX Component Architecture

The UX layer is composed of four logical modules.

```
Data Loader (Governed)
Query Engine (Read-Only)
Visualization Engine (Deterministic)
Interaction Layer
```

---

## 4.1 Data Loader (Governed)

Responsible for loading Layer-5 artifacts using **Registry Authority**.

Responsibilities:

* Resolve active snapshot via governance authority
* Resolve Layer-5 hash from snapshot
* Validate sidecar and integrity
* Load parquet dataset

### Authoritative Loader Specification

The UX must implement the `load_governed_dataset()` protocol:

1. **Resolve Snapshot**: `snapshot = resolve_active_snapshot()`
   - Must use governance registry or SIAP index.
   - Snapshots located in `governance/snapshots/siap_snapshot__{hash}.json`.
   - Must use deterministic resolution (no filesystem timestamps).
2. **Resolve Hash**: `artifact_hash = snapshot["artifact_hash_map"]["FINAL_L5"]`.
3. **Locate Artifact**:
   - `artifact_path = data/derived/layer5/final_ranking__{hash}.parquet`
   - `sidecar_path = data/derived/layer5/artifact__{hash}.meta`
4. **Validate Sidecar**:
   - `sidecar = load_json(sidecar_path)`
   - `assert sidecar["artifact_sha256"] == artifact_hash`
   - `assert sidecar["audit_validated"] == true`
5. **Verify Version**: `verify_schema_version_compatibility(sidecar["schema_version"])`.
6. **Verify Integrity**: `assert hash_sha256(artifact_path) == artifact_hash`.
7. **Load**: `dataset = read_parquet(artifact_path)`.
8. **Return Dataset**.

Constraints:

```
no filesystem-only discovery
no loading without sidecar validation
no loading if audit_validated is false
no pipeline recomputation
```

---

## 4.2 Query Engine (Read-Only)

Executes **read-only queries defined in UX_QUERY_SPEC.md**.

The query engine must operate **only on the verified dataset**. It must not access any upstream layers (L1-L4B).

---

## 4.3 Visualization Engine (Deterministic)

Responsible for rendering charts defined in **UX_RENDER_SPEC.md**.

The visualization engine must:

```
preserve numeric fidelity (int64 timestamps)
avoid derived metric computation
determine axis bounds dynamically from the dataset
```

---

## 4.4 Interaction Layer

Handles user interaction with the dashboard.

Forbidden interactions:

```
metric recalculation
ranking recomputation
direct upstream data requests
```

---

# 5. Artifact Discovery

Discovery must follow the **Registry Authority Principle**.

The UX layer is strictly forbidden from:
- Scanning `data/derived/layer5/` for the "newest" file.
- Using file modification times to determine authority.
- Inferring state from directory contents.

Authority is strictly defined by the **SIAP Snapshot** found in `governance/snapshots/`.

---

# 6. Dataset Structure

The Layer-5 dataset shape (symbol count, date range, evaluation frequency) is dynamic. The UX must discover these properties from the artifact at runtime.

Typical fields:

```
date (int64)
symbol (string)
quality_score (float)
dominance_percentile (float)
ctle_percentile_rank (float)
structural_rank (float)
```

---

# 7. Caching Strategy

Caching must preserve deterministic behavior.

Cache must invalidate when the **governed artifact hash** resolved from the SIAP snapshot changes.

---

# 8. Artifact Refresh Logic

The UX may periodically check for a new **active snapshot** in the registry.

Refresh cycle:
1. Detect update in `Governance Registry` or SIAP index.
2. Re-execute `load_governed_dataset()`.
3. Invalidate query cache.
4. Refresh UI.

---

# 9. Error Handling

The UX must handle the following cases gracefully:

### Missing/Invalid SIAP Snapshot
- Display: "Could not resolve active governance snapshot."

### Missing Artifact/Sidecar
- Display: "Governed artifact or sidecar missing from storage."

### Audit Failure
- Display: "Artifact failed audit validation. Visualization blocked."

### Incompatible Schema
- Display: "Unsupported Layer-5 artifact schema version."

The UX must never attempt to **bypass or repair** governance failures.

---

# 10. Security and Boundary Constraints

The UX layer enforces the **Determinstic Research Boundary**:

```
Pipeline (Computation) -> Authoritative Artifacts (Hashed) -> UX (Visualization)
```

The UX must not expose internal pipeline infrastructure or access upstream directories (`data/raw/`, `data/derived/layer2*`, etc.).

---

# 11. Governance Compliance

The UX layer operates under:
- `contracts/ux_data_contract.md`
- `SYSTEM_INVARIANTS_v1.5`
- `GOVERNANCE_BOUNDARY_MAP_v1.7`

Any UX change altering data interpretation or discovery logic constitutes a governance change and requires review.

---

# End of UX Architecture
