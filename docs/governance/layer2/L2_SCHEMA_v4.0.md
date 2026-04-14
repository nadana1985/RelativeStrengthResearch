# RS_OUTPUT_L2
Schema Version: L2_SCHEMA_v4.0
Tier: 1 — System Critical
Supersedes: v1.0, v2.0, v3.0
Governance Sensitivity: Constitutional

---------------------------------------------------------------------

0. VERSION INTENT

Version 4 resolves:

- Binding document version mismatch
- Over-strict property invariant bitwise requirement
- Over-scoped universe stability guard wording

Schema structure unchanged.
Governance consistency restored.
Long-term numeric upgrade survivability improved.

---------------------------------------------------------------------

1. BINDING DOCUMENT REFERENCE (CORRECTED)

The following document is binding:

L2_MATHEMATICAL_INVARIANTS_v2.0.md

If invariants document version changes,
Schema major version bump required.

No schema may reference a non-existent invariant document.

---------------------------------------------------------------------

2. STORAGE

Transitional Mode:
data/derived/layer2/{SYMBOL}_vs_BTC.json

Active Mode:
data/derived/layer2/{SYMBOL}__{sha256}.json

Sidecar required in Active Mode:
{SYMBOL}__{sha256}.meta.json

Production namespace must be append-only.

---------------------------------------------------------------------

3. FORMAT

JSON
UTF-8
"\n" newline only
No trailing whitespace

Canonical serialization mandatory:

json.dumps(sort_keys=True, separators=(",", ":"), ensure_ascii=False)

---------------------------------------------------------------------

4. SCHEMA (BINDING)

Schema is explicitly defined and universally governed by ARTIFACT_CONTRACTS_v3.0 (Layer 2 Artifact section).
No undeclared fields permitted.
No dynamic keys.
No null values.

---------------------------------------------------------------------

5. FLOATING-POINT ENFORCEMENT

- float64 only
- IEEE 754 compliant
- No float32
- No NaN
- No Infinity
- Explicit rounding policy must be declared
- Single-thread numeric execution required

Numeric environment fingerprint must include:

- python_version
- numpy_version
- blas_implementation
- os_version
- architecture
- container_hash

Change in fingerprint = Major version event.

---------------------------------------------------------------------

6. FREEZE GOVERNANCE RULE

If ts ≤ freeze_timestamp:

Values must remain bitwise identical under:

- Identical raw inputs
- Identical freeze timestamp
- Identical environment fingerprint
- Identical code identity

If any above change:

Major version bump required.
Full artifact re-baselining required.
Archive prior production artifacts.
Update governance registry.

---------------------------------------------------------------------

7. MATHEMATICAL INVARIANT ENFORCEMENT

L2_MATHEMATICAL_INVARIANTS_v2.0.md is binding.

Distinction clarified:

7.1 Artifact Determinism
Full artifact SHA256 must match bitwise
across identical Determinism Scope.

7.2 Property Invariant Tolerance

Property-based invariants such as:

r_t == ln(2)

May use strict tolerance:

abs(r_t - ln(2)) < 1e-15

These invariants verify mathematical correctness,
not cross-environment bitwise identity.

Artifact-level determinism remains bitwise strict.

---------------------------------------------------------------------

8. VALIDITY STATUS ENUM

Allowed:

VALID
INVALID_MISSING_START
INVALID_INSUFFICIENT_HISTORY
INVALID_ALIGNMENT_FAILURE

No other statuses permitted.

Validity logic must be deterministic under identical inputs.

---------------------------------------------------------------------

9. UNIVERSE STABILITY GUARD (SCOPED CORRECTION)

Universe stability enforcement applies ONLY to freeze boundary.

If:

- freeze_timestamp unchanged
- raw data ≤ freeze unchanged
- environment unchanged
- code unchanged

Then:

Count of VALID assets for timestamps ≤ freeze
must remain identical.

Changes to universe snapshot affecting timestamps > freeze
are permitted.

Post-freeze universe expansion must not retroactively
alter freeze-boundary VALID set.

Drift in freeze-boundary VALID count = HARD STOP.

---------------------------------------------------------------------

10. CROSS-ASSET ISOLATION

RS computation must be pure:

RS(asset) = f(raw_asset, raw_BTC, freeze, environment)

No shared mutable state.
No cross-asset dependency.
Batch ordering must not affect output.

Test:
Randomize asset execution order.
Hashes must remain identical.

---------------------------------------------------------------------

11. CROSS-ENVIRONMENT DETERMINISM

Environment matrix must include:

- ≥ 2 CPU architectures (where feasible)
- ≥ 2 thread configurations
- ≥ 2 OS builds (where feasible)

All must produce identical SHA256 artifact.

Mismatch blocks release.

Numeric library upgrades are constitutional events.

---------------------------------------------------------------------

12. VERSION SEMANTICS

Major version required if:

- Mathematical behavior changes
- Numeric environment changes
- Freeze logic changes
- Alignment rules change
- Validity logic changes
- Float precision or rounding changes
- Binding invariants document version changes

Minor version allowed only for:

- Documentation clarification
- Non-functional metadata additions (if schema unchanged)

---------------------------------------------------------------------

13. ACTIVE GOVERNANCE REQUIREMENTS

When Governance State = Active:

Artifact sidecar must embed all mandatory lineage metadata fields as defined in SYSTEM_INVARIANTS_v1.5 and ARTIFACT_CONTRACTS_v3.0.

Read-time verification mandatory.

---------------------------------------------------------------------

14. STRATEGIC CLASSIFICATION

Layer 2 is governance-equivalent to Layer 1.

Numeric environment upgrades are constitutional events.

Refactoring without version discipline is prohibited.

Long-term stability depends on:

- Environment locking
- Explicit re-baselining protocol
- Strict freeze boundary enforcement

---------------------------------------------------------------------

END OF L2_SCHEMA_v4.0