LAYER 2.7 — STRUCTURAL QUALITY ARCHITECTURE

Layer Type: Tier 2 — Interpretive Structural Evaluation
Authority Position: Above L2.6, Below L5
Mutation Rights: None
Structural Authority: L2.6 only
Resolution: Weekly
Path Dependency: Yes (via L2.6)
Recursion: No
Cross-Asset Awareness: Prohibited

1. POSITIONAL ROLE IN SYSTEM DAG

From the authoritative dependency graph 

ARTIFACT_CONTRACTS_v3.0

:

Structural_L2_6
    ↓
Metric_L2_7
    ↓
Final_Ranking_L5

Layer 2.7:

Consumes structural truth.

Evaluates structural quality.

Emits advisory artifact.

Does not participate in structural formation.

It is a regime quality auditor, not a structural engine.

2. INPUT CONTRACT (STRICT CONSUMPTION MODEL)

Authoritative input: STRUCTURAL_STATE_L2_6 (Weekly Parquet)

Must consume exactly:

date

open

high

low

close

structural_state

swing_high_flag

swing_low_flag

From 

L2_7_ARTIFACT_CONTRACT_v1.0

.

L2.7:

MUST treat structural_state as atomic.

MUST NOT recompute swings.

MUST NOT reinterpret transitions.

MUST NOT infer missing state.

All metrics at time t are:

𝑀
𝑡
=
𝑓
(
𝑠
𝑡
𝑟
𝑢
𝑐
𝑡
𝑢
𝑟
𝑎
𝑙
_
𝑠
𝑡
𝑎
𝑡
𝑒
𝑡
,
  
𝑂
𝐻
𝐿
𝐶
≤
𝑡
,
  
𝑠
𝑤
𝑖
𝑛
𝑔
_
𝑓
𝑙
𝑎
𝑔
𝑠
≤
𝑡
)
M
t
	​

=f(structural_state
t
	​

,OHLC
≤t
	​

,swing_flags
≤t
	​

)

Strictly forward-causal.

3. REGIME STRENGTH — FORMAL DEFINITION
3.1 Conceptual Definition

Regime Strength measures:

The internal directional persistence and structural expansion consistency of the current regime.

It evaluates whether the structure is:

Expanding cleanly (Bull: HH/HL sequence)

Contracting decisively (Bear: LL/LH sequence)

Without redefining structure.

3.2 Formal Strength Surface

Strength must be derived from:

Directional Consistency

Consecutive higher highs / lower lows consistency

Absence of structural violation within regime

Range Expansion Discipline

Current bar structural displacement relative to prior confirmed swing

Structural Acceleration

Magnitude of confirmed structural deltas within regime

Strength Score Requirements:

Backward-looking only.

May use regime-scoped accumulator.

Must declare accumulator policy (REGIME_SCOPED or CONTINUOUS).

Must reset on regime boundary if declared REGIME_SCOPED.

Inactive regimes → output 0.0 (per contract 

L2_7_ARTIFACT_CONTRACT_v1.0

).

4. REGIME DETERIORATION (EXHAUSTION)
4.1 Conceptual Definition

Deterioration measures:

Structural weakening detectable before structural break.

It must not use:

Future swing confirmation

Regime termination knowledge

Post-reversal hindsight

4.2 Formal Exhaustion Surface

Exhaustion may evaluate:

Gradient Decay

Reduction in structural displacement magnitude

Volatility Expansion Against Direction

Expansion not accompanied by structural advancement

Distance From Last Confirmed Swing

Measured strictly using confirmed swings at time t

Exhaustion must be:

Locally inferable.

Non-retroactive.

Not normalized across full regime length.

No future reversal detection allowed.

5. BREAKOUT EFFICIENCY
5.1 Definition Boundary

Breakout Efficiency measures:

Structural breach quality at the moment of breach.

It must:

Be defined at time t of breach.

Not use future follow-through.

Not retroactively upgrade prior bar.

5.2 Formal Components

At breach time t:

Identify confirmed structural breach event.

Measure displacement magnitude relative to recent regime volatility.

Measure breach clarity (clean break vs marginal penetration).

If follow-through return is used:

It must be recorded at t+k.

Must not modify t.

Breakout score[t] is immutable after computation.

Per 

L2_7_ARTIFACT_CONTRACT_v1.0

.

6. CONTINUATION CLEANLINESS
6.1 Definition

Continuation Cleanliness measures:

The degree to which the regime progresses without structural noise.

Noise defined as:

Excessive overlapping bars

Structural stagnation

Counter-trend displacement inside active regime

6.2 Architectural Discipline

Continuation must be incremental:

𝐶
𝑙
𝑒
𝑎
𝑛
𝑙
𝑖
𝑛
𝑒
𝑠
𝑠
𝑡
=
𝑔
(
𝐶
𝑙
𝑒
𝑎
𝑛
𝑙
𝑖
𝑛
𝑒
𝑠
𝑠
𝑡
−
1
,
Δ
𝑡
)
Cleanliness
t
	​

=g(Cleanliness
t−1
	​

,Δ
t
	​

)

Where:

Δt depends only on current bar and regime state.

Full-regime normalization prohibited.

Backward recomputation prohibited.

No re-segmentation allowed.

7. QUALITY SCORE COMPOSITION

Layer 2.7 emits:

compression_score

exhaustion_score

strength_score

quality_score

Per schema contract 

L2_7_ARTIFACT_CONTRACT_v1.0

.

7.1 Composition Law

quality_score must explicitly define:

Functional form

Weight mapping

Regime-conditional activation

Nonlinear transforms (if any)

Composition must be:

Explicit

Versioned

Documented

Deterministic

Any change requires version increment (per 

L2_7_METRIC_INVARIANTS_v2.1

).

Silent mutation prohibited.

8. DETERMINISM GUARANTEES

Must satisfy:

Determinism Invariant (

SYSTEM_INVARIANTS_v1.5

)

Canonical Parquet rules (

ARTIFACT_CONTRACTS_v3.0

)

Requirements:

float64 only

Deterministic reduction order

Single-thread or deterministic parallel

Row ordering: date ascending

No NaN

No null

Bitwise identical artifact under identical Determinism Scope.

Prefix determinism enforced under freeze.

9. FREEZE INTERACTION DISCIPLINE

From 

SYSTEM_INVARIANTS_v1.5

 and 

GOVERNANCE_BOUNDARY_MAP_v1.6

:

For freeze timestamp F:

No window may extend beyond freeze.

Accumulators must truncate cleanly.

No forward completion logic allowed.

Prefix ≤ F must be SHA-identical after appending new data.

If freeze mid-regime:

Regime-scoped accumulators truncate.

Continuous accumulators persist but do not reference >F.

No repaint allowed.

10. SENSITIVITY INTERACTION PHILOSOPHY

Layer 2.7:

Accepts upstream cascade from L2 and L2.6.

Must not mask upstream structural changes.

Must not dampen numeric cascade.

Per 

L2_6_STATE_MACHINE_INVARIANTS_v3.0

 (amplification allowed, masking forbidden).

Sensitivity must:

Declare drift measurement metric.

Register bound in Sensitivity Bound Registry.

Be versioned.

It is transparent — not stabilized.

11. OUTPUT SCHEMA CONTRACT

Authoritative schema (

L2_7_ARTIFACT_CONTRACT_v1.0

):

Column Order (binding):

date

compression_score

exhaustion_score

strength_score

quality_score

All:

float64

No null

No NaN

Snappy compression

Deterministic column order

Deterministic row order

Sidecar mandatory in Active mode (per 

ARTIFACT_CONTRACTS_v3.0

).

12. FAILURE MODES

Layer 2.7 INVALID if:

Uses forward data.

Retroactively updates prior rows.

Fails prefix determinism test.

Alters column order.

Emits undeclared fields.

Uses cross-asset normalization.

Introduces smoothing.

Masks upstream cascade.

Violates accumulator policy declaration.

Fails sensitivity registry registration.

Tier 2 Halt.

Upstream artifacts remain valid.

13. GOVERNANCE BOUNDARY WITH L2.6

Layer 2.7:

MAY:

Condition on structural_state.

Reset accumulators at state change.

MUST NOT:

Reinterpret state transitions.

Define alternative regime logic.

Smooth structural state.

Override swing flags.

Inject structural tolerances.

Reclassify regime types.

Structural authority is sealed in L2.6 (per 

L2_6_STATE_MACHINE_INVARIANTS_v3.0

).

L2.7 is subordinate to structural truth.

14. CONSTITUTIONAL SUMMARY

Layer 2.7 is:

Deterministic

Forward-causal

Freeze-stable

Cross-asset isolated

Non-mutating

Artifact-producing

Sensitivity-transparent

Version-governed

It evaluates structure.

It does not create structure.

It amplifies structural quality information.

It never repairs structure.