L2_7_METRIC_INVARIANTS_v2.2
Layer: METRIC_OUTPUT_L2_7
Tier: 2 (Interpretive Structural Layer)
Resolution: Weekly
Numeric: float64
Freeze-Bound: Yes
Path-Dependent: Yes (via L2.6)
Recursive: No

---------------------------------------------------------------------
0. POSITIONING (UNCHANGED)
---------------------------------------------------------------------

Layer 2.7 is interpretive, not foundational.

Governance protects:
- Determinism
- Freeze immutability
- Cross-asset isolation
- Schema stability

Governance does NOT freeze:
- Mathematical form
- Scale choice
- Regime-level modeling approach

---------------------------------------------------------------------
1. REGIME REFERENTIAL DISCIPLINE (UNCHANGED)
---------------------------------------------------------------------

structural_state[t] from L2.6 is authoritative.

L2.7 may condition on it.
L2.7 may not reinterpret or modify it.

---------------------------------------------------------------------
2. FORWARD CAUSALITY & FREEZE (UNCHANGED)
---------------------------------------------------------------------

No lookahead.
No centered windows.

Prefix ≤ F (Freeze boundary) must remain bitwise identical.

---------------------------------------------------------------------
3. ACCUMULATOR SEMANTIC SPECIFICATION (HARDENED CLARITY)
---------------------------------------------------------------------

3.1 Accumulator Policy Declaration (Unchanged)

Each metric must explicitly declare one of:

A. REGIME_SCOPED
   Accumulators reset when structural_state changes.

B. CONTINUOUS
   Accumulators continue across regime boundaries.

This policy must be:

- Declared in implementation documentation
- Embedded in version notes
- Included in artifact sidecar metadata as:
  "accumulator_policy": "REGIME_SCOPED" | "CONTINUOUS"

3.2 Initialization Baseline Requirement (NEW)

Each metric must explicitly define:

- Initial value at first dataset bar
- Initialization rule at first detected regime
- Baseline value upon first appearance of regime

This initialization rule must be:

- Deterministic
- Independent of future data
- Explicitly documented

Implicit initialization is prohibited.

3.3 Boundary Transition Semantics (NEW)

For CONTINUOUS accumulators, implementation must define:

- Whether value at regime boundary inherits previous value
- Whether decay, scaling, or normalization occurs
- Whether boundary applies transformation

For REGIME_SCOPED accumulators, implementation must define:

- Explicit reset baseline value
- Whether first bar of new regime uses baseline or immediate update

Boundary behavior must be:

- Deterministic
- Fully specified
- Not dependent on regime duration

3.4 Semantic Mutation Control

Changing any of:

- Reset baseline value
- Initialization rule
- Boundary transformation rule
- Decay parameters

Requires:

- Version increment
- Artifact re-baseline
- Changelog entry describing semantic shift

Silent semantic drift is prohibited.

---------------------------------------------------------------------
4. PATH DEPENDENCE & DRIFT MONITORING (REFINED)
---------------------------------------------------------------------

4.1 Drift Is Expected

Small structural changes in L2.6 may cause
large metric shifts in L2.7.

This is acceptable.

4.2 Empirical Stability Monitoring (Advisory)

While not constitutionally enforced,
Layer 2.7 SHOULD be evaluated using:

- Historical perturbation tests
- Regime boundary sensitivity analysis
- Long-regime drift profiling

These are validation responsibilities,
not invariant violations.

Absence of such testing is not a halt condition,
but strongly discouraged.

---------------------------------------------------------------------
5. QUALITY SCORE COMPOSITION DISCIPLINE (STRENGTHENED)
---------------------------------------------------------------------

5.1 Composition Must Be Explicitly Defined

quality_score must define:

- Exact formula
- Weighting scheme (if any)
- Nonlinear transforms (if any)
- Regime-conditioned mapping (if any)

This definition must exist in:

- Code comments
- Version changelog
- Model documentation

5.2 Composition Changes Require Version Increment

Any modification to:
- Weight values
- Functional form
- Normalization method

Requires:

- Minor or major version increment
- Artifact re-baseline

Silent formula mutation prohibited.

5.3 STRUCTURAL PROPAGATION GUARANTEE (NEW)

Implementation must enforce explicit structural event injection:

Q_t = Q_base(t) + gamma * I_t

Where I_t=1 iff structural state flips.

- Monotonic Causal Propagation: If structural_state flips, Q_t MUST shift.
- No Masking: It is prohibited to smooth or hide the injection term.
- No Instability: Injection must be additive and instantaneous (no compounding).

Gamma must be a fixed, governed constant.

---------------------------------------------------------------------
6. DETERMINISM (CLARIFIED)
---------------------------------------------------------------------

6.1 Artifact Identity Requirement (Unchanged)

Under identical:
- Inputs
- Freeze timestamp
- Code identity
- Environment

Artifact must be bitwise identical.

6.2 Reduction Order Clarification

Deterministic reduction order is required
if aggregation is order-sensitive.

Parallel execution is allowed only if
resulting artifact remains bitwise identical.

No tolerance band permitted.

This maintains determinism
without escalating numeric paranoia.

---------------------------------------------------------------------
7. CROSS-ASSET ISOLATION (UNCHANGED, STRICT)
---------------------------------------------------------------------

Metrics must be computed per asset independently.

Cross-sectional normalization prohibited.

Changing Asset A must not alter Asset B.

Violation → Audit Reject.

---------------------------------------------------------------------
8. FAILURE SEVERITY (UNCHANGED FROM v2.0)
---------------------------------------------------------------------

L2.7 violations:

→ Tier-2 Reject
→ Ranking suspension
→ Audit failure

Do NOT invalidate upstream structural artifacts.

---------------------------------------------------------------------
9. FINAL ASSERTION
---------------------------------------------------------------------

Layer 2.7 is:

Forward-causal
Freeze-stable
Deterministic
Cross-asset isolated
Version-governed

But remains:

Interpretive
Evolvable
Research-flexible

Governance protects reproducibility,
not modeling rigidity.

---------------------------------------------------------------------
10. EMPIRICAL STABILITY VALIDATION (ELEVATED FROM ADVISORY)
---------------------------------------------------------------------

Layer 2.7 must be included in regression validation suite covering:

- Structural perturbation (single-bar insertion)
- Regime boundary sensitivity
- Long-regime drift behavior

This is not a constitutional invariant,
but a required audit checklist item for production promotion.

Failure to include L2.7 in regression validation
blocks production activation.

---------------------------------------------------------------------
11. DETERMINISM CLARIFICATION (ADDITION)
---------------------------------------------------------------------

Freeze protection guarantees prefix identity (≤ freeze).

Determinism guarantees full artifact identity
under identical determinism scope.

Both conditions must hold.

END OF L2_7_METRIC_INVARIANTS_v2.1