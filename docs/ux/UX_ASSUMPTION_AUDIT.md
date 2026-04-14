# UX Architecture Assumption Audit

## 1. Confirmed Contract-Safe UX Rules
* **Content-Addressable Loading**: The UX documentation acknowledges that artifacts are content-addressed (`final_ranking__{sha256}.parquet`) and must be treated as immutable snapshots.
* **Read-Only Interface**: The UX layer correctly restricts itself to read-only queries and asserts that it must not modify artifacts, recalculate rankings, or trigger pipeline recomputations, honoring the Determinism Invariant.
* **Deterministic Boundary Respect**: The UX correctly enforces the logical boundary where Pipeline = computation and UX = visualization.

## 2. Assumptions Not Guaranteed by Contracts
* **Dataset Shape and Symbol Counts**: UX documentation assumes a fixed universe size ("symbols ≈ 234"). The authoritative contracts dictate that symbol counts are governed by the Universe Snapshot Registry (`universe_snapshot.json`); `234` is an **UNVERIFIED ASSUMPTION**.
* **Timestamp Frequency**: UX documentation explicitly specifies "weekly timestamps" and a 7-day interval (`UX_QUERY_SPEC.md`, `UX_DATA_PIPELINE.md`). `ARTIFACT_CONTRACTS_v3.0.md` and `SYSTEM_INVARIANTS_v1.5.md` do not enforce a 7-day frequency; they only mandate UTC milliseconds. The fixed 7-day interval is an **UNVERIFIED ASSUMPTION**.
* **Scaled Metric Ranges**: `ux_data_contract.md` assumes `dominance_percentile`, `ctle_percentile_rank`, and `structural_rank` are all scaled 0–100. While the field names imply percentiles, the contracts (`ARTIFACT_CONTRACTS_v3.0.md`) do not explicitly define the value constraints or normalization method, making this a **DE FACTO ASSUMPTION**.

## 3. Governance Boundary Violations
* **Sandbox & Invalidation Blindness**: The UX documentation assumes it can read any `final_ranking__*.parquet` file in the namespace. However, `SYSTEM_INVARIANTS_v1.5.md` requires that production validity is binary and gated behind `audit_validated = true` securely stored in the artifact sidecar. The UX fails to verify whether a discovered artifact is production-valid, a sandbox result, or invalidated by an audit rejection.
* **Authority Registry Bypass**: The UX does not consult the Governance Registry or SIAP System State to find the authoritative pipeline outputs, opting instead to scrape the filesystem. This bypasses the SIAP (System Integrity Attestation Protocol) anchored state.
* **Direct Upstream Access in UI Scripts**: The script `ui/generate_layer4_ui_index.py` attempts to scan `data/derived/layer4` (an upstream computation layer). This violates the strict architectural boundary defined in `docs/ux/UX_ARCHITECTURE.md` which states: "The UX layer must never influence pipeline computation" and "The UX layer may only consume the Layer-5 artifact."

## 4. Artifact Discovery Risks
* **Sidecar Ignorance**: UX artifact discovery logic completely ignores the mandatory sidecar file (`{artifact_name}__{sha256}.meta.json`). `ARTIFACT_CONTRACTS_v3.0.md` strictly states that a missing or mismatched sidecar "invalidates artifact".
* **Highest Timestamp/Version Heuristic**: The UX attempts to discover the latest artifact by identifying the "highest timestamp" or "highest version". This is unsafe and non-deterministic because a newly written file could be a failed run, a sandbox run, or lack an audit validation. Discovery must exclusively utilize the globally audited registry/SIAP snapshot.
* **Legacy Script Drift**: Non-existent directory references in `ui/generate_layer4_ui_index.py` (pointing to `data/derived/layer4`) indicate that the UX codebase has drifted from the actual governed storage structure.

## 5. Schema Drift Risks
* **Type Assumption (Datetime)**: `ux_data_contract.md` declares the `date` column type as `datetime`. `ARTIFACT_CONTRACTS_v3.0.md` rules strictly enforce that timestamps must be `int64` (UTC milliseconds). Expecting a datetime object directly from the Parquet representation creates a schema incompatibility risk.
* **Schema Version Blindness**: The UX loads Parquet files without verifying the embedded `Schema Version` metadata (e.g., `L5_SCHEMA_v1.0`). `ARTIFACT_CONTRACTS_v3.0.md` requires that schema mutations trigger version increments, meaning the UX is prone to failure if the schema upgrades, as it does not validate compatibility semantics.
* **Column Ordering Constraints**: The UX treats Parquet columns by name, but `ARTIFACT_CONTRACTS_v3.0.md` strictly governs column ordering as binding for serialization constraints.

## 6. Recommended UX Architecture Corrections
1. **Sidecar & Integrity Verification**: Update the Data Loader in `UX_ARCHITECTURE.md` to require reading the accompanying `.meta.json` file. The UX must check `audit_validated = true` and verify the SHA256 hashes prior to loading the `.parquet` dataset.
2. **Registry-Driven Discovery**: Disable directory-scanning heuristics ("find latest timestamp"). UX artifact discovery must query the `Governance Registry` or the `System Integrity Snapshot (SIAP)` to identify the authoritative production `Layer-5` artifact.
3. **Data Type Alignment**: Update `ux_data_contract.md` to reflect the `int64` (UTC ms) datatype for dates. Perform frontend conversion to `datetime` strictly at the visualization rendering step, never at the schema contract level.
4. **Remove Hardcoded Shape Analytics**: Remove all hardcoded assumptions about universe size (~234) and step intervals (weekly / 7 days) from the UX query and rendering specifications. Read the `Universe Snapshot` metadata to determine bounds dynamically. 
5. **Schema Version Check**: Integrate a pre-load schema version check in `UX_ARCHITECTURE.md` to explicitly reject artifacts with unsupported `Schema Version` tags.
6. **Deprecate Direct Upstream Scripts**: Remove or refactor scripts like `ui/generate_layer4_ui_index.py` that access non-L5 data or upstream directories, ensuring the UI remain strictly isolated to the visualization layer.
