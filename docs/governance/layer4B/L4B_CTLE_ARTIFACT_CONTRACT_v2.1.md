# L4B_CTLE_ARTIFACT_CONTRACT_v2.1

## 0.1 MICRO-PATCH RECORD
Removed residual `asset_id` references.
Unified canonical identifier to `symbol`.
Classification: Patch Version.

## 0.2 PHASE 3 MIGRATION (CTLE v2 SCHEMA)
Introduced `delta_t`, `regime_phase`, `event_timestamp`, `event_age`.
Marked `ctle_score` and `ctle_percentile_rank` as DEPRECATED (derived from `delta_t`).
Added `ctle_version = "v2_schema"` and `schema_mode = "coexistence"`.
Binary activation requires schema conformance.

## 0. POSITIONING
Tier classification: Tier-1. L4B represents the final composite accumulation before cross-sectional rank generation; any determinism failure here irreparably poisons downstream allocations.
Freeze-bound status: Strictly Freeze-Bound.
Determinism scope definition: Multi-Thread, Multi-Environment Bitwise Deterministic. No permitted tolerances.
Cross-sectional authority scope: Enforced across absolute universe boundaries per snapshot.
L4B has NO structural authority.

## 1. MATHEMATICAL SURFACE (FORMALLY DEFINED)

### 1.1 Composite Surface
$$
CTLE_i = \sum (w_k * M_{k,i})
$$

Constraints:
* w_k fixed and versioned
* float64 only
* IEEE 754 enforced
* Reduction order: Metrics accumulated in deterministic fixed metric order (explicit metric index order). Cross-sectional ordering uses symbol lexicographic ordering. Single-threaded execution required unless bitwise identity proven.
* No dynamic weighting
* No volatility scaling
* No smoothing

### CTLE DOMAIN RULE

CTLE MUST evaluate divergence in RS behavior.

Definition:

CTLE measures mismatch between:

```
RS structural behavior (ALT vs BTC dominance)
and BTC movement context
```

NOT:

```
independent ALT price vs BTC price divergence
```

### DEPENDENCY CONSISTENCY RULE

CTLE MUST consume:

* L2 RS level (R_t)
* L2.6 RS-based structure
* L2.7 RS-based quality metrics

If upstream layers operate in price domain:

```
CTLE output is INVALID
```

### 1.2 Rank Surface
rank_i = deterministic position in stable_sorted_list

Sorting discipline:
* Primary key: ctle_score descending
* Secondary key: symbol ascending (UTF-8 string compare)
* Stable sort mandatory.
* No implicit ranking allowed.

### 1.3 Percentile Surface
$$
P_i = (count\_below_i / N) * 100
$$

Constraints:
* N fixed per universe snapshot
* No renormalization across freeze boundary
* No smoothing
* No tolerance band
* float64 only
* Declare deterministic counting algorithm

## 2. CROSS-SECTION INPUT HASH (EXPANDED SURFACE)
CrossSectionInputHash includes:
* Universe snapshot version
* Freeze timestamp
* L2 structural artifact hash
* L2.7 metric artifact hash
* CTLE formula version
* Weight configuration version
* Percentile formula version
* Tie-break policy version
* Sensitivity registry version
* Canonical time index definition
* Code identity hash
* Environment fingerprint
* Constitution version

Hash mismatch → HARD STOP
No truncated hash surfaces allowed anywhere.
No artifact issuance allowed.

## 3. SCHEMA (BINDING)
Matches ARTIFACT_CONTRACTS_v3.0:

Column Order (binding):
1. date
2. symbol
3. delta_t
4. regime_phase
5. event_timestamp
6. event_age
7. ctle_score               (DEPRECATED - Derived)
8. ctle_percentile_rank     (DEPRECATED - Derived)

> [!WARNING]
> DEPRECATION NOTICE: `ctle_score` and `ctle_percentile_rank` will be removed in Phase 4.

The canonical identifier for cross-sectional ordering is symbol.
No alternate identifiers are permitted.

Constraints:
* No additional columns permitted.
* float64 required for all numeric fields (except event_timestamp int64).
* No nulls.
* Snappy compression.
* Row order: date ascending, symbol ascending.
* Schema version: v2_schema

## 4. NUMERIC ENVIRONMENT LOCK
Determinism scope includes:
* python_version
* numpy_version
* BLAS implementation
* OS version
* architecture
* container_hash

Constraints:
* OMP_NUM_THREADS = 1 mandatory
* Parallel reduction prohibited unless proven bitwise identical.
* Environment change = Major version event.

## 5. FREEZE BOUNDARY GOVERNANCE
Prefix Determinism Test:
For freeze F:
Recompute after appending new data.
Prefix ≤ F must be bitwise identical.

Definitions/Rules:
* Universe expansion allowed only post-freeze
* Freeze-bound N preserved historically
* No cross-run rank instability allowed for frozen dates
* Violation → Tier 1 Halt.

## 6. SENSITIVITY BOUND REGISTRY (MANDATORY)
L4B must register:
* max_rank_displacement_threshold
* max_percentile_drift_threshold

Perturbation protocol:
* Single-bar structural shift
* Single-asset metric perturbation
* Universe membership addition

Sensitivity evaluation must:
* Quantify absolute rank displacement
* Quantify percentile delta
* Compare against registry thresholds

Threshold violation → CI Block.

## 7. STORAGE ENFORCEMENT
Production namespace must:
* Be append-only
* Use content-addressable naming
* Embed SHA256 in filename
* Require sidecar metadata
* Validate sidecar at read-time
* Block overwrite unless identical SHA256

Sidecar mandatory fields:
* artifact_sha256
* cross_section_input_hash
* upstream_artifact_hashes
* code_identity_hash
* environment_fingerprint
* constitution_version
* governance_state
* audit_validated
* freeze_timestamp
* universe_snapshot_version
* sensitivity_registry_version

Missing field → artifact invalid.
Overwrite allowed only if identical SHA256.

## 8. ACTIVATION REQUIREMENTS
L4B may transition Transitional → Active only if:
* Determinism matrix passes (multi-CPU, multi-thread)
* Freeze prefix stable
* CrossSectionInputHash verified
* Sensitivity bounds registered and validated
* CI environment matrix active
* Production namespace isolation enforced
* Governance State embedded in artifact metadata

No manual override permitted.
Binary activation rule.

## 9. FAILURE CONDITIONS
Failure conditions:
1. Implicit ranking usage
2. OS-dependent ordering
3. Float dtype downgrade
4. Schema drift
5. Missing metadata
6. Hash mismatch
7. Sidecar mismatch
8. Cross-asset contamination
9. Freeze repaint
10. Sensitivity threshold breach

Tier 1 breach → Immediate Halt
Namespace lock required.

## 10. FINAL ASSERTION
L4B is:
* Deterministic
* Cross-sectionally stable
* Freeze-bound
* Tier-1 governed
* Storage-enforced
* Constitution-embedded

All references to legacy identifier `asset_id` have been permanently removed from the L4B documentation suite.
The canonical cross-sectional identifier is `symbol`.
Any document referencing `asset_id` is invalid for production governance.
