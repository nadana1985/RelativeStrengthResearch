# L2_6_ACTIVATION_PROTOCOL_v1.0
Layer: STRUCTURAL_STATE_L2_6
Tier: 1 — System Critical
Resolution: Weekly
Governance Status: Transitional → Active Preparation

## 1. Baseline Artifact Generation Procedure

- **Deterministic Universe Snapshot**: The canonical universe must be explicitly frozen via the latest `UNIVERSE_DOMINANCE_WEEKLY` artifact. Asset ingress/egress is strictly locked for the generation run. Requires computation of a strict `UNIVERSE_HASH` covering the exact asset list, sorted canonically, including inclusion timestamps.
- **Freeze Timestamp**: `freeze_timestamp_ms` must be identically bound to the Tier 1 parent dependency limit. Any row `date > freeze_timestamp_ms` during baseline generation is formally transient and excluded from Prefix hashing.
- **Canonical Time Index**: All weekly structural indices must be sorted ascending by date, asserting rigorous monotonicity per `validate_index_monotonicity()` enforcing positional alignment.
- **Environment Fingerprint Capture**: The Python version, NumPy backend, OS architecture, and active container SHA256 must be captured synchronously at runtime and documented in the artifact lineage headers.
- **Full Historical Recompute**: A singular execution process (no threads, no splits) must walk the entire historical index `1...n` across all snapshot assets per `L2_6_STATE_MACHINE_INVARIANTS_v3.0` enforcing the `S[i] = TransitionMatrix[S[i-1]][Event[i]]` forward passage.
- **Compression & Schema Enforcement**: Output dataset must be verified against `ARTIFACT_CONTRACTS_v3.0`, serialized as `float64` schema where numbers apply, employing `UTF-8` exact string literals for states, and strictly compressed using algorithmic standard Snappy into `.parquet`.
- **Artifact Storage**: Written permanently to the designated active artifact repository pool `data/governed/L2_6/`.

## 2. Hash Locking Protocol

Every structural enforcement pillar must be mathematically hashed and immutably pinned to prevent downstream or ambient execution drift.

- **TRANSITION_MATRIX_HASH**:
  - *Computation*: Generated via deterministic `json.dumps(TransitionMatrix, sort_keys=True, separators=(',', ':'))` utilizing standard SHA256 at `src_v2/layer2_6/core/transition_matrix.py`.
  - *Storage*: Embedded identically in the Governance Registry and `MATRIX_HASH` Python constant.
  - *Version Binding*: Permanently locked to `L2_6_TRANSITION_MATRIX_v1.0`.

- **SENSITIVITY_REGISTRY_HASH**:
  - *Computation*: SHA256 of the UTF-8 `L2_6_SENSITIVITY_BOUND_REGISTRY_v1.1.md` payload.
  - *Storage*: Governance Registry Entry.
  - *Version Binding*: Prevents arbitrary dampening definitions without governance signatures.

- **CODE_IDENTITY_HASH**:
  - *Computation*: Canonical combined SHA256 across all tracked Python core/enforcement scripts in `src_v2/layer2_6/`. Must strictly define: sorted file paths ascending, explicitly read as exact UTF-8 file content, exclusively utilizing `LF` line-ending normalization. Must strictly exclude `__pycache__` directories and implicitly bypass file modification timestamps.
  - *Storage*: Registry and runtime logs.

- **UNIVERSE_SNAPSHOT_HASH**:
  - *Computation*: SHA256 derived from the exact explicit computational asset list. The list must be strictly sorted alphabetically ascending, bundled exactly with each asset's respective inclusion timestamps, preventing undetected universe drift.
  - *Storage*: Governance Registry Entry.

- **DETERMINISM_SCOPE_HASH**:
  - *Computation*: SHA256 over canonical JSON serialization of the determinism scope (`numpy_version`, `python_version`, `os_environment`, `container_sha`, `universe_snapshot_hash`). Must be serialized with strictly sorted keys, no whitespace variance (e.g., `separators=(',', ':')`), and UTF-8 encoded.
  - *Storage*: Governance Registry Entry.
  - *Version Binding*: Renders the determinism scope immutable under Active state, explicitly locking the environment footprint rather than merely logging it. This hash MUST be strictly recomputed dynamically inside CI and identically compared against the registry constraint prior to execution boot.

- **FULL_ARTIFACT_SHA256**:
  - *Computation*: Standard SHA256 algorithm over the entirety of the newly produced baseline `.parquet` file payload.

- **PREFIX_SHA256 (≤ freeze)**:
  - *Computation*: Canonical Serialization Logical hash. To prevent ambient parquet-encoder divergence, process strictly as: Load the `.parquet`, slice purely to rows where `date <= freeze_timestamp_ms`, extract columns in immutable canonical order. Convert to CSV byte-stream (delimiter=`,`, newline=`\n`, no quoting, float64 formatted strictly with python `repr()`), encode as UTF-8, and perform SHA256 upon this resulting byte sequence.
  - *Storage*: The Governance Registry constraints. Used directly by `validate_prefix_freeze_stability()`.

## 3. Governance Registry Entry Template

> [!NOTE]
> All governance registry execution entries are strictly append-only. A future architectural hardening layer will mandate these registry blocks be cryptographically signed, enforcing exclusive architectural deployment authority.

```json
{
  "layer_id": "STRUCTURAL_STATE_L2_6",
  "governance_status": "ACTIVE",
  "activation_timestamp_utc": "[YYYY-MM-DDTHH:MM:SSZ]",
  "freeze_timestamp_ms": [13-digit Unix Epoch],
  "versions": {
    "architecture": "L2_6_STRUCTURAL_ARCHITECTURE_v1.1",
    "transition_matrix": "L2_6_TRANSITION_MATRIX_v1.0",
    "sensitivity_bound": "L2_6_SENSITIVITY_BOUND_REGISTRY_v1.1",
    "boundary_spec": "L2_6_BOUNDARY_SPEC_v1.0",
    "state_machine_invariants": "L2_6_STATE_MACHINE_INVARIANTS_v3.0"
  },
  "hashes": {
    "transition_matrix": "[SHA256]",
    "sensitivity_registry": "[SHA256]",
    "code_identity": "[SHA256]",
    "universe_snapshot": "[SHA256]",
    "determinism_scope_hash": "[SHA256]",
    "artifact_full": "[SHA256]",
    "artifact_prefix": "[SHA256]"
  },
  "determinism_scope": {
    "numpy_version": "[vX.Y.Z]",
    "python_version": "[v3.X.Y]",
    "os_environment": "[architecture_str]",
    "container_sha": "[OPTIONAL: IMAGE SHA]"
  },
  "enforcement_classes": {
    "matrix_drift": "BLOCKING",
    "prefix_drift": "BLOCKING",
    "backward_mutation": "BLOCKING",
    "catastrophic_drift": "BLOCKING",
    "amplification_ratio": "ADVISORY"
  }
}
```

## 4. Namespace Freeze Protocol

- **Pre-Activation Artifacts**: Any pre-existing `L2_6` output files, legacy structural artifacts, or Transitional `.parquet` fragments must be transferred into `data/archive/legacy_L2_6/`, rendering the production target namespace entirely vacuous.
- **Namespace Lock**: Post-activation, the artifact path `data/governed/L2_6/` is locked under strict append-only constraints matching the `PREFIX_SHA256`. 
- **Version Escalation**: Once Active, no mutation to the logic, smoothing buffers, parameter boundaries (`SWING_WINDOW_N=2`), or transition table mappings is legally authorized without invoking a mandatory Major Version Bump (e.g., to `v2.x`), fully retiring the `v1.x` namespace footprint natively.
- **Deactivation Protocol**: Completing a Version Escalation to `v2.x` fundamentally requires executing a formal Deactivation procedure on `v1.x`. The parent `governance_status` transitions explicitly to `ARCHIVED`, permanently terminating all future CI execution under the `v1.0` signature and crystallizing the ultimate `.parquet` dataset as the permanent historical anchor.

## 5. Reproducibility Audit Procedure

To certify determinism independent of runtime state fragments, the process mandates a blind double-run mechanism.

1. **Clear Runtime Cache**: Reboot container or environment shell.
2. **Execution A**: Transmit the exact deterministic constraints (Snapshot + Freeze_ms), generate the full historic payload, compute `FULL_ARTIFACT_SHA256_A` and `PREFIX_SHA256_A`. Store output as `/tmp/A.parquet`.
3. **Clear Runtime Cache**: Reboot container or environment shell.
4. **Execution B**: Repeat parameter initialization identically. Generate historic payload, compute `FULL_ARTIFACT_SHA256_B` and `PREFIX_SHA256_B`. Store output as `/tmp/B.parquet`.
5. **Comparison**: 
    - Assert `FULL_ARTIFACT_SHA256_A == FULL_ARTIFACT_SHA256_B`
    - Assert `PREFIX_SHA256_A == PREFIX_SHA256_B`
    - Execute `validate_prefix_freeze_stability` on overlapping bounds to mechanically assert bitwise identicality.
6. **Abort Trigger**: If a single byte deviates, the execution determinism fails system requirements and tier activation halts unconditionally.

## 6. Activation Authorization Criteria

The `L2_6_STRUCTURAL_ARCHITECTURE` system becomes officially eligible to label itself **ACTIVE** within Production if and only if **ALL** the following constraints successfully assert `TRUE`:

- [ ] Validated Execution: Double-run reproducibility audit guarantees 100.0% parity.
- [ ] Validated Engine Totality: System booted and dynamically passed runtime `_validate_totality()` asserting zero missing mapping transitions across the 6x7 core mechanism.
- [ ] Validated Forward Lock: Run validation confirming zero backward index mutations successfully passed.
- [ ] Validated Schema: Output artifact adheres definitively strictly to `ARTIFACT_CONTRACTS_v3.0` formats (string literal states, snappy parquet).
- [ ] Validated Scope Integrity: The executed transition matrix runtime `MATRIX_HASH` fundamentally matched the pre-compiled declarative structural governance specification.
- [ ] Locked Parameters: The exact parameter values (`INITIAL_STATE="ACCUMULATION"`, `SWING_WINDOW_N=2`) exist as hardcoded values, without ambient mutation risks.

---

L2.6 Activation Plan enforces immutability,
freeze stability, determinism scope locking,
and constitutional governance compliance.
Layer 2.6 is eligible for Active state
only after successful execution of this protocol.
