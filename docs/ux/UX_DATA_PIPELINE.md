# UX Data Pipeline — Artifact Delivery and Loading

## 1. Purpose

This document defines the **data delivery pipeline between the governed research system and the UX visualization layer**.

The UX data pipeline is responsible for:

* locating Layer-5 artifacts
* loading artifacts safely
* exposing datasets to the visualization layer
* preserving deterministic system guarantees

The UX data pipeline **does not compute research metrics**.
Its role is limited to **transporting and loading Layer-5 artifacts for visualization**.

---

# 2. System Data Flow

The full system pipeline is structured as follows:

```text id="flow01"
Raw Market Data
        ↓
Layer 1 — Data Ingestion
        ↓
Layer 2 — Relative Strength
        ↓
Layer 2.6 — Structural State
        ↓
Layer 2.7 — Regime Metrics
        ↓
Layer 4B — CTLE Divergence
        ↓
Layer 5 — Composite Ranking
        ↓
Layer-5 Artifact
        ↓
UX Data Pipeline
        ↓
UX Visualization Layer
```

The UX data pipeline **begins only after Layer-5 artifact generation**.

---

# 3. Authoritative Artifact Source

The UX data pipeline must read data exclusively from:

```id="artifactsource01"
data/derived/layer5/
```

Authoritative artifacts follow content-addressable naming:

```id="artifactsource02"
final_ranking__{hash}.parquet
```

Each artifact must be accompanied by a mandatory JSON sidecar:

```id="artifactsource03"
artifact__{hash}.meta
```

---

# 4. Artifact Discovery (Registry-Driven)

The UX data pipeline is strictly forbidden from scanning directories for the "latest" artifact. Discovery must be **Registry-Driven**.

Authoritative discovery procedure:

1. **Resolve Active Snapshot**: Locate the governed **SIAP Snapshot** in `governance/snapshots/`.
   - Pattern: `siap_snapshot__{hash}.json`
   - Must use deterministic resolution via governance authority.
2. **Resolve Artifact Hash**: Extract `artifact_hash_map["FINAL_L5"]` from the snapshot.
3. **Construct Paths**:
   - Parquet: `data/derived/layer5/final_ranking__{hash}.parquet`
   - Sidecar: `data/derived/layer5/artifact__{hash}.meta`

---

# 5. Dataset Loading and Validation

The dataset must be loaded using the **Governed Loader Protocol**.

1. **Validate Sidecar**:
   - Parse `artifact__{hash}.meta` as JSON.
   - `assert sidecar["artifact_sha256"] == artifact_hash`
   - `assert sidecar["audit_validated"] == true`
2. **Verify Integrity**:
   - `assert compute_sha256(artifact_path) == artifact_hash`
3. **Schema Compatibility**:
   - Verify `schema_version` matches supported UX capabilities.
3. **Execute Load**:
   - Load `.parquet` file into memory as a read-only dataset.

Constraints:

```id="loading02"
no filesystem-only indexing
no partial artifact mutation
no bypass of audit_validated flag
```

---

# 6. Dataset Schema

The Layer-5 dataset contains the following fields:

```id="schema01"
date (int64)
symbol (string)
quality_score (float)
dominance_percentile (float)
ctle_percentile_rank (float)
structural_rank (float)
```

The UX must discover dynamic universe dimensions (symbol count, date range) from the dataset. All hardcoded assumptions (~234 symbols, fixed weekly intervals) are prohibited.

---

# 7. Artifact Version Handling

Artifacts are **content-addressed** and immutable snapshots of the pipeline state.

When an update is detected in the **Governance Registry** or SIAP index:

1. **Invalidate** current memory cache.
2. **Resolve** new artifact hash via snapshot.
3. **Validate** new sidecar.
4. **Reload** dataset.
5. **Refresh** UI components.

---

# 8. Refresh Mechanism

The UX data pipeline may periodically check the **authoritative registry pointer** (not the filesystem) for new active snapshots.

Recommended interval: **5–15 minutes**.

---

# 9. Caching Strategy

Caching is permitted for performance but must be strictly tied to the **governed artifact hash**.

Forbidden caching:

```id="cache02"
cross-artifact merging
artifact mutation
persisting results from invalidated artifacts
```

Cache must invalidate immediately upon artifact hash change in the registry.

---

# 10. Error Handling

The UX data pipeline must fail safely upon governance violations.

### Discovery Errors
- "Active governance snapshot could not be resolved."

### Validation Errors
- "Artifact sidecar missing or invalid."
- "Audit validation failed (audit_validated=false)."

### Integrity Errors
- "Artifact SHA256 mismatch."

The UX must never attempt to **repair or ignore** these conditions.

---

# 11. Performance Considerations

The Layer-5 dataset typically contains thousands of rows and is designed for full in-memory loading by the UX layer.

Recommended approach:
1. Load authoritative dataset once.
2. Execute in-memory queries for UI state.
3. Refresh only when registry authority updates.

---

# 12. Security and Governance Boundaries

The UX data pipeline enforces the **Final Governance Boundary**.

Forbidden access to upstream/internal directories:

```id="security01"
data/raw/
data/derived/layer2/
data/derived/layer2_6/
data/derived/layer2_7/
data/derived/layer4/
```

Only **Layer-5** artifacts resolved via the **SIAP Snapshot** are permitted for UX consumption.

---

# 13. Determinism Preservation

The UX data pipeline is a **pure delivery mechanism** for deterministic research artifacts.

```id="determinism01"
UX must not modify artifacts
UX must not recompute rankings
UX must not trigger pipeline execution
```

---

# 14. Governance Compliance

The UX data pipeline operates under:
- `contracts/ux_data_contract.md`
- `SYSTEM_INVARIANTS_v1.5`
- `GOVERNANCE_BOUNDARY_MAP_v1.7`

---

# 15. System Boundary

The UX data pipeline enforces the final deterministic gate:

```id="boundary01"
Pipeline → produces research artifacts (Governed)
UX → visualizes results (Isolated)
```

---

# End of UX Data Pipeline
