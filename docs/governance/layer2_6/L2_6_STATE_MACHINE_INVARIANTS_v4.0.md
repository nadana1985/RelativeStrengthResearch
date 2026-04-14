L2_6_STATE_MACHINE_INVARIANTS_v4.0
Layer: STRUCTURAL_STATE_L2_6
Tier: 1 — System Critical
Resolution: Weekly
Numeric: float64 (IEEE 754 only)
Freeze-Bound: Yes
Recursive: Yes
Path-Dependent: Yes

Binding Authorities:

L2_MATHEMATICAL_INVARIANTS_v2.0

L2_SCHEMA_v4.0

ARTIFACT_CONTRACTS_v3.0

GOVERNANCE_BOUNDARY_MAP_v1.6

L2.6 Data Contract (STRUCTURAL_STATE_L2_6 schema)

0. REVISION INTENT

v4.0 hardens implementation discipline against the structural repaint flaw by:

- Enforcing strict backward-causal confirmation (x[t-N] = max(x[t-2N], ..., x[t])).
- Declaring Structural Timestamp Authority (confirmation time, not candidate time).
- Solidifying the Non-Repaint Proof.

This is a semantic mutation event requiring a major version increment.
No global invariant modified.
No determinism scope expanded.
No architecture changed.

1. TRANSITION MATRIX IMPLEMENTATION DISCIPLINE
1.1 Strict Table Requirement (Mandatory)

The state transition graph MUST be implemented as an explicit, immutable transition table:

TransitionMatrix[PreviousState][EventClass] -> NextState

It is FORBIDDEN to implement transition logic exclusively via nested if/else chains.

Reason:
Nested branching risks:

Implicit fallthrough

Order-dependent ambiguity

Undocumented gaps

State explosion under rare edge conditions

1.2 Totality Enforcement

At initialization time, system MUST validate:

For every:
PreviousState ∈ STATE_ENUM
EventClass ∈ EVENT_ENUM

There exists exactly one NextState.

Validation failure:
→ Runtime abort
→ Tier 1 Halt

No default branch permitted.

1.3 Immutability Rule

TransitionMatrix must be:

Defined once

Immutable at runtime

Not dynamically mutated

Not extended via configuration file

Mutation requires:
Major version bump
Registry update
Re-baselining

2. SWING CONFIRMATION WINDOW — INDEX DISCIPLINE

⚠ Recursive systems fail silently when index semantics drift.

2.1 Positional Index Authority

Swing confirmation MUST strictly use backward-causal logic:
x[t-N] = max(x[t-2N], ..., x[t])

Must use:

Explicit integer positional indices

Not:

Pandas rolling()

Implicit alignment

Label-based slicing

Time-based reindexing

Correct pattern:

for i in range(2N, len(data)):
    window = highs[i-2N : i+1]

Incorrect patterns:

df.loc[t-N:t+N]

df.rolling()

groupby + apply with implicit index shifts

Reason:
Pandas alignment can change behavior across versions, and symmetric windows break causality.

2.2 Structural Timestamp Authority (MANDATORY)

- structural_state[t] represents CONFIRMATION time, not candidate time.
- Swing occurs at t-N but is confirmed at t.
- All downstream consumers must interpret state timestamps as confirmation timestamps.

No ambiguity allowed.

2.3 Freeze-Window Interaction Discipline

Swing confirmation must be computed entirely backward.
Rows > freeze_index + N are truncated before recursion.

Failure to enforce backward confirmation
→ prefix divergence
→ repaint
→ Tier 1 Halt

2.4 Deterministic Index Mapping

Before swing logic:

DataFrame must be:

Strictly sorted by date ascending

Reindexed to integer range(0, n)

Verified no duplicate dates

Index must not depend on original file index.

3. RECURSION IMPLEMENTATION DISCIPLINE
3.1 Single Forward Pass Only

Recursive structural_state must be computed:

In one forward pass:

for i in range(1, n):
    S[i] = TransitionMatrix[S[i-1]][Event[i]]

Prohibited:

Backward passes

Vectorized state inference

Multi-pass reconciliation

Post-hoc smoothing

Recursive determinism must be transparent.

3.2 No Hidden State Caches

It is forbidden to:

Store previous state externally

Cache swing points globally

Use class-level mutable state

Each asset must compute:

StructuralState(asset) = f(weekly_OHLC, freeze, environment)

Cross-asset isolation enforced.

4. UPSTREAM NUMERIC CASCADE BOUNDARY

⚠ L2.6 is an amplifier of L2 numeric changes.

This is expected and governed upstream.

4.1 Cascade Acceptance Rule

If L2 numeric environment changes
(per L2_MATHEMATICAL_INVARIANTS_v2.0):

Then structural output MAY change.

This is not a violation.

It is a constitutional numeric event.

Requires:

Major version bump (L2)

Re-baselining of L2.6

Archive previous artifacts

Registry update

4.2 Boundary Separation Rule

L2.6 MUST NOT:

Introduce tolerance buffers to “absorb” upstream drift

Use rounding to mask upstream precision changes

Modify comparisons to reduce sensitivity

Amplification is permitted.
Masking is forbidden.

5. WEEKLY AGGREGATION DISCIPLINE (REASSERTED)

Weekly bars must be constructed using:

open = first daily open
high = max daily high
low = min daily low
close = last daily close

Using only rows ≤ freeze_timestamp_ms.

No implicit resampling.

No timezone dependence.

No forward fill.

6. REPAINT PREVENTION (FINAL FORM)

Repaint defined as:

Any change in structural_state[t] where weekly_close ≤ freeze
under identical determinism scope.

6.1 Non-Repaint Guarantee

For any append M ≥ 1:
state_new(i) = state_old(i) ∀ i ≤ F

Proof Sketch:
Since classification at index i depends only on data ≤ i,
and confirmation occurs at time i+N,
once index i ≤ F is confirmed,
future data cannot alter its classification.

6.2 Freeze Stability Clause

No bar ≤ F may be reclassified after freeze.
No provisional region exists inside frozen prefix.

Detection:

Compute prefix SHA256.

Recompute.

Compare prefix.

Mismatch:
→ Tier 1 Halt
→ Namespace Lock
→ CI Block

Swing flags ≤ freeze are immutable.

7. SERIALIZATION (UNCHANGED)

Column order (binding):

date

open

high

low

close

structural_state

swing_high_flag

swing_low_flag

Row order: date ascending
Compression: Snappy
float64 only
No null structural_state

Per ARTIFACT_CONTRACTS_v3.0.

8. FAILURE SCENARIOS — IMPLEMENTATION LEVEL

Scenario A — Implicit Transition Gap
Cause:
Nested if/else leaves edge unhandled.

Detection:
TransitionMatrix completeness validation fails.

Blocked by:
Section 1.2 Totality Enforcement.

Scenario B — Pandas Rolling Drift
Cause:
rolling() changes behavior across versions.

Detection:
Cross-environment SHA mismatch.

Blocked by:
Positional Index Authority Rule.

Scenario C — Freeze Truncation Before Confirmation
Cause:
Truncate dataset before swing window computed.

Detection:
Prefix mismatch.

Blocked by:
Freeze-Window Interaction Discipline.

Scenario D — Upstream Numeric Upgrade
Cause:
L2 float implementation change.

Detection:
Full artifact SHA mismatch.

Resolution:
Major version bump and re-baseline.

Not a defect.
A governed numeric event.

9. FINAL ASSERTION

L2.6 is:

Recursive
Path-dependent
Nonlinear
Amplifying
Freeze-bound

State explosion is controlled through:

Strict transition table implementation

Positional index swing confirmation

Single-pass recursion

Explicit freeze ordering

Upstream numeric governance discipline

Under identical:

L2 prefix

Freeze timestamp

Universe snapshot

Code identity

Environment fingerprint

L2.6 MUST produce:

Bitwise identical prefix
Zero repaint
Total transition graph determinism
Zero cross-asset contamination

If not:

Tier 1 Halt.

END OF L2_6_STATE_MACHINE_INVARIANTS_v4.0