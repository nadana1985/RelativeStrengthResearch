UX Data Loader Specification — Governed Artifact Loader
1. Purpose

This document defines the authoritative data loader protocol for the UX layer.

The loader is responsible for safely retrieving and validating the Layer-5 research artifact before it is exposed to the visualization engine.

The loader enforces the final governance boundary:

Pipeline → produces deterministic artifacts
UX → visualizes governed artifacts

The UX loader must not compute research metrics or modify artifact contents.

2. Governance Authority

The UX loader operates under the authority of:

SYSTEM_INVARIANTS_v1.5

ARTIFACT_CONTRACTS_v3.0

GOVERNANCE_BOUNDARY_MAP_v1.7

contracts/ux_data_contract.md

These rules require:

deterministic artifact discovery
sidecar validation
audit validation
artifact integrity verification

Failure to satisfy these rules must block visualization.

3. Authoritative Artifact Location

Layer-5 artifacts are stored in:

data/derived/layer5/

Artifact naming format:

final_ranking__{sha256}.parquet

Every artifact must include a JSON sidecar:

artifact__{sha256}.meta

Artifacts are content-addressable immutable snapshots.

4. Snapshot Authority

The active artifact must be resolved using the System Integrity Attestation Protocol (SIAP) snapshot.

Snapshots are stored in:

governance/snapshots/

Snapshot naming format:

siap_snapshot__{hash}.json

Snapshots contain:

artifact_hash_map

The UX loader must resolve the artifact using:

artifact_hash_map["FINAL_L5"]
5. Snapshot Resolution Priority

The loader must determine the active snapshot using the following authority order:

1. Governance Registry pointer (preferred)
2. SIAP snapshot index
3. Deterministic snapshot ordering

The loader must never use filesystem modification timestamps.

Forbidden discovery methods:

directory scanning heuristics
"latest file" logic
timestamp inference
6. Governed Loader Protocol

The UX loader must implement the following protocol.

load_governed_dataset()
Step 1 — Resolve Active Snapshot
snapshot = resolve_active_snapshot()

Snapshot must originate from:

governance/snapshots/
Step 2 — Resolve Artifact Hash

Extract Layer-5 artifact hash:

artifact_hash = snapshot["artifact_hash_map"]["FINAL_L5"]
Step 3 — Construct Artifact Paths
artifact_path = data/derived/layer5/final_ranking__{artifact_hash}.parquet
sidecar_path  = data/derived/layer5/artifact__{artifact_hash}.meta
Step 4 — Validate Sidecar Metadata

Load and validate metadata:

sidecar = load_json(sidecar_path)

Required validations:

sidecar["artifact_sha256"] == artifact_hash
sidecar["audit_validated"] == true

Artifacts failing validation must be rejected.

Step 5 — Verify Artifact Integrity

The loader must recompute the artifact hash:

computed_hash = sha256(artifact_path)

Verify:

computed_hash == artifact_hash

If mismatch occurs:

reject artifact
display integrity error
Step 6 — Verify Schema Version

Verify compatibility:

verify_schema_version_compatibility(
    sidecar["schema_version"]
)

Unsupported schema versions must block loading.

Step 7 — Load Dataset

Load the dataset:

dataset = read_parquet(artifact_path)

Dataset must be treated as:

read-only
immutable
governance-validated
Step 8 — Return Dataset

Return the validated dataset to the UX query engine.

return dataset
7. Loader Reference Implementation

Example pseudocode:

def load_governed_dataset():

    snapshot = resolve_active_snapshot()

    artifact_hash = snapshot["artifact_hash_map"]["FINAL_L5"]

    artifact_path = (
        "data/derived/layer5/"
        f"final_ranking__{artifact_hash}.parquet"
    )

    sidecar_path = (
        "data/derived/layer5/"
        f"artifact__{artifact_hash}.meta"
    )

    sidecar = load_json(sidecar_path)

    assert sidecar["artifact_sha256"] == artifact_hash
    assert sidecar["audit_validated"] == True

    verify_schema_version_compatibility(
        sidecar["schema_version"]
    )

    computed_hash = sha256(artifact_path)

    assert computed_hash == artifact_hash

    dataset = read_parquet(artifact_path)

    return dataset
8. Loader Constraints

The UX loader must enforce the following rules:

no artifact discovery via directory scanning
no loading without sidecar validation
no loading if audit_validated == false
no modification of dataset
no recomputation of pipeline metrics
9. Cache Management

Caching is allowed but must follow governance rules.

Cache key:

artifact_hash

Cache must invalidate when:

artifact_hash changes
snapshot authority changes

Forbidden caching behavior:

cross-artifact merging
partial artifact reuse
mutation of cached dataset
10. Error Handling

The loader must fail safely when governance violations occur.

Snapshot Failure
"Unable to resolve active governance snapshot."
Missing Artifact
"Governed Layer-5 artifact not found."
Sidecar Validation Failure
"Artifact sidecar validation failed."
Audit Validation Failure
"Artifact failed audit validation."
Integrity Failure
"Artifact SHA256 integrity verification failed."

The UX layer must never attempt to bypass governance validation.

11. Performance Considerations

Layer-5 artifacts are designed for full in-memory loading.

Recommended strategy:

1. Load dataset once
2. Execute in-memory queries
3. Refresh only when artifact hash changes

Typical dataset size allows sub-second loading.

12. Determinism Enforcement

The UX loader preserves deterministic guarantees by enforcing:

content-addressable artifact loading
sidecar validation
hash verification
schema compatibility checks

The loader must never:

modify artifacts
alter metric values
trigger pipeline recomputation
13. System Boundary

The UX loader enforces the final deterministic boundary:

Pipeline → produces research artifacts (Governed)
UX Loader → validates artifacts
UX Engine → visualizes results

This boundary guarantees reproducible research dashboards.

End of UX Data Loader Specification