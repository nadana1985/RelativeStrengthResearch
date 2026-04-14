LAYER 2.6 — STRUCTURAL STATE MACHINE ENGINE
L2_6_STRUCTURAL_ARCHITECTURE_v2.0

Tier: 1 — System Critical
Resolution: Weekly
Recursive: Yes
Freeze-Bound: Yes
Determinism Scope: Constitutional

Supersedes: v1.1
Change Classification: Semantic Mutation (Structural Repaint Resolution)

Binding Authorities:

SYSTEM_INVARIANTS_v1.5

ARTIFACT_CONTRACTS_v3.0

L2_MATHEMATICAL_INVARIANTS_v2.0

L2_SCHEMA_v4.0

L2_6_STATE_MACHINE_INVARIANTS_v3.0

GOVERNANCE_BOUNDARY_MAP_v1.6

0. REVISION INTENT

Version 2.0 eliminates the formal L2.6 structural repaint flaw:

- Replaces symmetric swing detection with strict backward-causal confirmation.
- Formalizes Structural Timestamp Authority (confirmation time, not candidate time).
- Declares Structural Confirmation Lag as a mandatory design tradeoff.
- Provides rigorous Non-Repaint Proof.

This is a semantic mutation event. Version escalation to v2.0 is mandatory.
All historical artifacts generated under previous versions are deprecated.

1. ARCHITECTURAL POSITIONING

Layer 2.6 consumes:

RS_OUTPUT_L2 (aligned daily)
→ Weekly OHLC aggregation (≤ freeze)
→ Swing confirmation
→ Deterministic structural recursion
→ STRUCTURAL_STATE_L2_6 (Parquet)

It produces a Tier 1 artifact governed under ARTIFACT_CONTRACTS_v3.0.

This layer defines Structural Truth.

Layer 2.6 is:

Recursive

Path-dependent

Nonlinear

Freeze-bound

Deterministic

2. INPUT SURFACE

Authoritative Inputs:

Weekly OHLC (derived from L2-aligned daily)

freeze_timestamp_ms

Determinism scope:

Raw L1 hash

L2 artifact hash

Environment fingerprint

Code identity

Universe snapshot

Canonical time index

No cross-asset inputs permitted.
Isolation mandatory.

3. STATE ENUMERATION (EXPLICIT & FROZEN)

STATE_ENUM is finite, closed, and immutable:

STATE_ENUM = {
    ACCELERATION_BULL,
    DECELERATION_BULL,
    ACCUMULATION,
    ACCELERATION_BEAR,
    DECELERATION_BEAR,
    DISTRIBUTION
}

Rules:

No dynamic states

No implicit "UNKNOWN"

No null structural_state

Enum order frozen

Any addition/removal → Major version bump

State count is constitutionally fixed unless major revision declared.

4. STRUCTURAL STATE ENCODING

structural_state MUST be encoded as:

UTF-8 string

Exact enum literal

Case-sensitive

No ordinal encoding

No implicit mapping

Rationale:

String encoding prevents silent ordinal drift and preserves schema clarity.

Changing encoding type requires:

Schema version bump

Major architecture version bump

5. INITIAL STATE DEFINITION (LOCKED)

INITIAL_STATE is:

INITIAL_STATE = ACCUMULATION

This value:

Is constant

Does not depend on data

Does not depend on first event

Does not depend on slope

Structural recursion begins at index 0 with INITIAL_STATE.

This eliminates dataset-length-dependent entry behavior.

Changing INITIAL_STATE requires:

Major architecture version bump

Full artifact re-baselining

6. EVENT ENUMERATION (EXPLICIT & TOTAL)
EVENT_ENUM = {
    HIGHER_HIGH_CONFIRMED,
    LOWER_HIGH_CONFIRMED,
    HIGHER_LOW_CONFIRMED,
    LOWER_LOW_CONFIRMED,
    STRUCTURE_BREAK_UP,
    STRUCTURE_BREAK_DOWN,
    RANGE_BEHAVIOR
}

Events derive strictly from:

Confirmed swing highs/lows

Structural break logic

Local slope direction

No implicit or composite events allowed.

7. EVENT RESOLUTION DISCIPLINE

Exactly one EventClass MUST be assigned per bar.

If multiple structural conditions are simultaneously true, the following precedence order applies:

STRUCTURE_BREAK_UP / STRUCTURE_BREAK_DOWN

HIGHER_HIGH_CONFIRMED / LOWER_LOW_CONFIRMED

HIGHER_LOW_CONFIRMED / LOWER_HIGH_CONFIRMED

RANGE_BEHAVIOR

Resolution must be deterministic.

If ambiguity cannot be resolved via precedence, execution must abort.

Default fallthrough prohibited.

8. GOVERNED PARAMETERS

The following parameter is constitutionally governed:

SWING_WINDOW_N = 2

Rules:

Integer constant

Must be embedded in code identity hash

Must be embedded in artifact lineage metadata

Changing value requires Major architecture version bump

No dynamic configuration permitted.

9. SWING CONFIRMATION ENGINE

Swing confirmation must use strict backward-causal logic:

Formal confirmation surface:
x[t-N] = max(x[t-2N], ..., x[t])

Constraints:

Positional integer indexing only

No pandas rolling()

No label slicing

No time-based indexing

9.1 STRUCTURAL TIMESTAMP AUTHORITY (MANDATORY)

- structural_state[t] represents CONFIRMATION time, not candidate time.
- Swing occurs at t-N but is confirmed at t.
- All downstream consumers must interpret state timestamps as confirmation timestamps.

No ambiguity allowed.

9.2 EXPLICIT CONFIRMATION LAG DECLARATION

Structural confirmation lag = N bars.

This is an intentional tradeoff for freeze stability.

9.3 EDGE WINDOW BEHAVIOR

For indices:

i < 2N
or
i > len(data) - 1

Swing confirmation is impossible.

In these regions:

swing_high_flag = 0

swing_low_flag = 0

EventClass = RANGE_BEHAVIOR

Structural recursion still executes normally.

No delayed recursion start permitted.

9.4 NON-REPAINT PROOF (MANDATORY)

For any append M ≥ 1:

state_new(i) = state_old(i) ∀ i ≤ F

Proof Sketch:
Since classification at index i depends only on data ≤ i,
and confirmation occurs at time i+N,
once index i ≤ F is confirmed,
future data cannot alter its classification.

No provisional states permitted.

9.5 FREEZE STABILITY CLAUSE

No bar ≤ F may be reclassified after freeze.
No provisional region exists inside frozen prefix.
Freeze Interaction Discipline:

Truncation is explicit:
Rows > F are truncated before evaluation.

Failure → Tier 1 Halt.

10. TRANSITION MATRIX (CONSTITUTIONAL CORE)

Structure:

TransitionMatrix[PreviousState][EventClass] → NextState

Properties:

Immutable

Fully defined

No default branches

No nested if/else

Validated at initialization

10.1 TOTALITY ENFORCEMENT

For every:

PreviousState ∈ STATE_ENUM
EventClass ∈ EVENT_ENUM

There must exist exactly one NextState.

Missing mapping → Runtime Abort
Duplicate ambiguity → Runtime Abort

10.2 TRANSITION MATRIX HASH DISCIPLINE

TransitionMatrix must be:

Defined as static data structure

Included in code identity hash

Serialized deterministically

Hash-embedded in artifact lineage metadata

Any change requires:

Major architecture version bump

Full artifact re-baselining

11. RECURSION MODEL

Single forward pass only:

S[0] = INITIAL_STATE
For i in 1..n:
    S[i] = TransitionMatrix[S[i-1]][Event[i]]

Prohibited:

Backward passes

Multi-pass smoothing

Vectorized state inference

Retroactive mutation

Hidden caches

12. WEEKLY AGGREGATION DISCIPLINE

Weekly bars constructed as:

open = first daily open
high = max daily high
low = min daily low
close = last daily close

Using only rows ≤ freeze_timestamp_ms.

UTC only.
No timezone shifts.
No forward fill.

13. FREEZE BEHAVIOR

For any weekly_close ≤ freeze:

Recompute after new data appended.

Prefix SHA256 must match bitwise.

Violation:

Tier 1 Halt

Namespace Lock

CI Block

Freeze propagates from L2.
L2.6 must not reinterpret freeze.

14. NUMERIC CASCADE ACCEPTANCE

Upstream L2 numeric change MAY alter structure.

L2.6 MUST NOT:

Introduce tolerance buffers

Round to mask drift

Modify comparisons to reduce sensitivity

Amplification permitted.
Masking forbidden.

15. INVARIANT SURFACES

Layer 2.6 enforces:

Determinism

No Lookahead

Cross-Asset Isolation

Schema Freeze

Path Dependence Transparency

All per SYSTEM_INVARIANTS_v1.5.

16. FAILURE MODES

A. Transition Gap → Abort
B. Event Ambiguity → Abort
C. Freeze Repaint → Namespace Lock
D. Cross-Asset Contamination → Audit Reject
E. Parameter Drift Without Version Bump → Constitutional Violation

17. SENSITIVITY DISCLOSURE

Layer 2.6 is path-dependent.

Sensitivity metric (advisory):

Structural state flip count under ±1 tick RS perturbation

Measured over fixed historical window

Sensitivity registry entry required for Active governance state.

18. ARCHITECTURAL DECLARATION

Layer 2.6 is:

Finite-state

Fully enumerated

Transition-total

Single-pass recursive

Freeze-stable

Path-dependent

Cross-asset isolated

Deterministic

Schema-frozen

Governance-bound Tier 1 artifact

Under identical:

L2 prefix

Freeze timestamp

Universe snapshot

Code identity

Environment fingerprint

Layer 2.6 MUST produce:

Bitwise identical prefix ≤ freeze

Zero repaint

Total transition determinism

Zero cross-asset drift

If not:

Tier 1 Halt.

END OF L2_6_STRUCTURAL_ARCHITECTURE_v2.0