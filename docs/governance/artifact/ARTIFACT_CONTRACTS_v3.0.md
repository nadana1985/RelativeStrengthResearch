ARTIFACT_CONTRACTS_v3.0
Constitutionally Aligned – Enforcement-Sealed – Production-Grade

Authoritative Constitution: SYSTEM_INVARIANTS_v1.5
Authoritative Governance Map: GOVERNANCE_BOUNDARY_MAP_v1.6

Governance State at time of specification: Transitional
Binding upon transition to Active.

No invariant modified.
No layer redesigned.
No new invariant introduced.

====================================================================
0. GLOBAL ARTIFACT GOVERNANCE RULES (BINDING)
====================================================================

0.1 Canonical Serialization (Must Be Restated Per Artifact)

JSON:
- json.dumps(sort_keys=True, separators=(",", ":"), ensure_ascii=False)
- UTF-8 encoding only
- "\n" newline only
- Deterministic list ordering
- No trailing whitespace
- Deterministic key order exactly as declared in schema
- No dynamic keys
- No undeclared fields

Parquet:
- Deterministic column ordering (explicit schema order)
- Deterministic row ordering (explicit sort rule per artifact)
- float64 only (IEEE 754)
- Snappy compression ONLY
- No nondeterministic writer metadata
- No implicit dtype coercion
- Writer library version locked via dependency lockfile
- Any auto-generated timestamp or variable metadata fields must be stripped
- Writer metadata fields must be deterministic

Timestamps:
- int64
- UTC
- Milliseconds
- Canonical time index required

Deviation invalidates artifact.

--------------------------------------------------------------------

0.2 Column Order Enforcement Rule

Column ordering is part of schema identity.

Reordering columns:
- Is a schema change
- Requires schema version increment
- Invalidates artifact if undeclared

Applies to:
- JSON key order
- Parquet column order

--------------------------------------------------------------------

0.3 No Dynamic Fields Rule (Global)

Artifacts may not contain undeclared fields.
Presence of any field not explicitly defined in schema invalidates artifact.

No optional business fields permitted.

--------------------------------------------------------------------

0.4 Metadata Embedding Model (Uniform Across System)

Primary artifact file:
- Contains only business data.

Mandatory sidecar file:
- {artifact_name}__{sha256}.meta.json
- Must include SAME SHA256 as artifact filename
- Must include artifact_sha256 field matching filename
- Content-addressable
- Stored in same directory

Sidecar Integrity Rule:
- Sidecar SHA256 must be computed independently
- Sidecar hash must be embedded inside artifact lineage metadata
- Artifact is invalid if:
  - Sidecar missing
  - Sidecar artifact_sha256 mismatch
  - Sidecar modified independently
  - Sidecar hash mismatch

Parquet internal metadata is NOT authoritative.
Registry-only reference is NOT sufficient.

--------------------------------------------------------------------

0.5 No Optional Metadata Rule

All declared metadata fields are mandatory.
Missing, null, or undefined metadata fields invalidate artifact.

No optional governance metadata permitted.

--------------------------------------------------------------------

0.6 Content-Addressable Naming Model (Production Namespace Only)

Production artifact naming:

{artifact_name}__{sha256}.ext

Sidecar naming:

{artifact_name}__{sha256}.meta.json

Rules:
- Same logical artifact + identical SHA256 → allowed
- Same logical artifact + different SHA256 → new filename required
- Direct overwrite prohibited
- Sidecar and artifact SHA256 must match

Production namespace must be append-only.

--------------------------------------------------------------------

0.7 Activation Rule (Binary)

Artifact is production-valid ONLY IF:

- Governance State = Active
- audit_validated = true
- Sidecar metadata present
- All mandatory metadata fields present
- SHA256 validated
- Sidecar SHA256 validated
- Upstream hashes verified
- Stored in production namespace
- Naming matches content-addressable convention

Otherwise artifact is INVALID.

Binary. No partial validity.

====================================================================
1. GLOBAL ARTIFACT DEPENDENCY GRAPH (AUTHORITATIVE)
====================================================================

Raw_L1
→ RS_L2
→ Structural_L2_6
→ Metric_L2_7
→ CTLE_L4B
→ Final_Ranking_L5

Parallel branch:
RS_L2 → Anti_Beta_L4A

Final_Ranking_L5 depends on:
- Structural_L2_6
- Metric_L2_7
- CTLE_L4B
- Universe Snapshot Registry
- Freeze Authority Registry
- Constitution Version Registry
- Governance State Registry

Audit_Report depends on:
- All production artifacts
- Stage Registry
- Execution Registry
- DAG Definition Registry

Registry depends on:
- Constitution approval metadata

====================================================================
2. ARTIFACT CONTRACTS
====================================================================

--------------------------------------------------------------------
ARTIFACT: RAW_INGESTION_L1
Tier: 1
--------------------------------------------------------------------

Storage:
- Path: data/raw/
- Format: JSON
- Namespace: Production
- Content-addressable required AFTER freeze enforcement

Canonical Serialization:
- JSON canonical (see section 0.1)
- Keys ordered exactly:
  1. symbol
  2. interval
  3. data
- Each candle ordered:
  ts, open, high, low, close, volume
- Strictly sorted by ts ascending
- Appended data must maintain strict ascending ordering
- Out-of-order append invalidates artifact
- UTF-8 only
- UTC ms timestamps

Schema:
symbol (string, non-null)
interval (string, non-null)
data (list, non-null)

Candle:
ts (int64, non-null)
open (float64, non-null)
high (float64, non-null)
low (float64, non-null)
close (float64, non-null)
volume (float64, non-null)

Schema Version: L1_SCHEMA_v1.0
Column order binding.

API Mutation Strategy:
If exchange backfills historical candles:

IF ts ≤ freeze_timestamp:
- Archive previous raw file
- Create new content-addressable version
- Version increment required
- Registry update required
- Prior artifact retained

IF ts > freeze_timestamp:
- Append allowed
- Must preserve strict ascending ts
- Recompute required

Direct overwrite prohibited.

--------------------------------------------------------------------
ARTIFACT: RS_OUTPUT_L2
Tier: 1
--------------------------------------------------------------------

Storage:
- Path: data/derived/layer2/
- Format: JSON
- Content-addressable required

Canonical Serialization:
- JSON canonical
- Keys ordered:
  1. symbol
  2. rs_curve
  3. validity_status
  4. flags
- rs_curve strictly sorted by ts ascending
- float64 precision only
- UTF-8
- UTC ms

Schema:
symbol (string, non-null)
rs_curve (list, non-null)
  ts (int64)
  val (float64)
validity_status (string, non-null)
flags (list[string], non-null)

Schema Version: L2_SCHEMA_v1.0
Column order binding.

--------------------------------------------------------------------
ARTIFACT: STRUCTURAL_STATE_L2_6
Tier: 1
--------------------------------------------------------------------

Storage:
- Format: Parquet
- Compression: Snappy
- Row ordering: date ascending
- Writer library locked via dependency lockfile
- Variable metadata stripped

Column Order (binding):
1. date
2. open
3. high
4. low
5. close
6. structural_state
7. swing_high_flag
8. swing_low_flag

float64 required.
No null in structural_state.

Schema Version: L2_6_SCHEMA_v1.0

--------------------------------------------------------------------
ARTIFACT: METRIC_OUTPUT_L2_7
Tier: 2
--------------------------------------------------------------------

Storage:
- Format: Parquet
- Compression: Snappy
- Row ordering: date ascending
- Writer library locked
- Variable metadata stripped

Column Order (binding):
1. date
2. compression_score
3. exhaustion_score
4. strength_score
5. quality_score

All float64.

Schema Version: L2_7_SCHEMA_v1.0
Sensitivity bound reference mandatory.

--------------------------------------------------------------------
ARTIFACT: ANTI_BETA_L4A
Tier: 2
--------------------------------------------------------------------

Storage:
- Format: JSON

Canonical Serialization:
- JSON canonical
- Ordered keys:
  1. relative_strength_score
  2. correlation_rho
  3. classification
- UTF-8

No additional fields allowed.

Schema Version: L4A_SCHEMA_v1.0

--------------------------------------------------------------------
ARTIFACT: CTLE_L4B
Tier: 1
--------------------------------------------------------------------

Storage:
- Format: Parquet
- Compression: Snappy
- Row ordering: date, symbol ascending
- Writer library locked
- Variable metadata stripped

Column Order (binding):
1. date
2. symbol
3. delta_t
4. regime_phase
5. event_timestamp
6. event_age
7. ctle_score               (DEPRECATED)
8. ctle_percentile_rank     (DEPRECATED)

> [!WARNING]
> DEPRECATION NOTICE: Legacy score fields will be removed in Phase 4.

float64 required (int64 for event_timestamp).

Schema Version: v2_schema

--------------------------------------------------------------------
ARTIFACT: FINAL_RANKING_L5
Tier: 1
--------------------------------------------------------------------

Storage:
- Format: Parquet
- Compression: Snappy
- Row ordering: date, symbol ascending
- Writer library locked
- Variable metadata stripped

Column Order (binding):
1. ctle_percentile_rank
2. date
3. dominance_percentile
4. quality_score
5. structural_rank
6. symbol

No nulls in percentile fields.
float64 required.

Schema Version: L5_SCHEMA_v1.0

Activation requires audit_validated = true.

--------------------------------------------------------------------
ARTIFACT: GOVERNANCE_REGISTRY
Tier: 1
--------------------------------------------------------------------

Format: JSON
Content-addressable naming required
Append-only
Immutable post-release

Must include:
- Constitution Version Registry
- Governance State Registry
- Execution Registry
- Stage Registry
- DAG Definition Registry
- Universe Snapshot Registry
- Sensitivity Bound Registry
- Freeze Authority Registry
- Approval Authority Registry
- registry_hash (self-hash over canonical registry content)

registry_hash:
- Computed over canonical JSON content excluding registry_hash field
- Embedded in registry
- Must match filename SHA256

Schema Version: GR_SCHEMA_v1.0

Version increment semantics:
Major: structural registry change
Minor: additive non-breaking update
Patch: metadata correction only

Overwrite prohibited.

--------------------------------------------------------------------
ARTIFACT: AUDIT_REPORT
Tier: 1
--------------------------------------------------------------------

Format: JSON
Content-addressable
Immutable

Ordered Keys:
1. audit_run_hash
2. constitution_version
3. governance_state
4. activation_status
5. stage_registry_hash
6. execution_registry_hash
7. dag_definition_hash
8. artifact_hash_map
9. environment_profile_ids
10. environment_matrix_results
11. ci_result_summary
12. determinism_status
13. schema_status
14. freeze_status
15. contamination_status
16. result

Environment Profile Rule:
- environment_profile_ids must match registry-defined profiles
- Unregistered profile invalidates audit

Schema Version: AUDIT_SCHEMA_v1.0

Audit artifact governed by same canonical JSON rules.

--------------------------------------------------------------------
SANDBOX ARTIFACT RULES (ALL TYPES)
--------------------------------------------------------------------

Namespace: data/sandbox/

Must include in metadata:
execution_mode = sandbox

Must NOT include:
audit_validated
production namespace eligibility
content-addressable production naming

Sandbox artifacts cannot be consumed by production pipeline.

--------------------------------------------------------------------
PRODUCTION STORAGE ENFORCEMENT
--------------------------------------------------------------------

Production namespace must be:
- OS permission isolated
- Append-only enforced
- Write restricted to authorized execution context
- Hash-verified at read-time
- Sidecar verified at read-time
- Overwrite blocked unless identical hash

--------------------------------------------------------------------
SYSTEM-WIDE FAILURE CONDITIONS
--------------------------------------------------------------------

Artifact invalidated if:
- Canonical serialization violated
- Column order changed without version bump
- Undeclared field present
- Sidecar metadata missing
- Sidecar hash mismatch
- Artifact/sidecar SHA mismatch
- Hash mismatch
- Upstream lineage mismatch
- Sandbox artifact enters production
- Registry version mismatch
- Constitution mismatch
- Governance State ≠ Active during production issue
- Environment profile unregistered
- Universe collapse across layers (U_L2 ≠ U_L2_6 ≠ U_L2_7 ≠ U_L4B ≠ U_L5)

Tier 1 breach → Immediate Halt.

====================================================================
END OF ARTIFACT_CONTRACTS_v3.0
====================================================================