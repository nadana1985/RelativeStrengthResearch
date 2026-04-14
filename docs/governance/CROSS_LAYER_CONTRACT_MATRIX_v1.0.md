
# CROSS_LAYER_CONTRACT_MATRIX_v1.0

Status: Binding (v2 Architecture)
Supersedes: None
Tier: System Integration Authority

Authoritative References:
- SYSTEM_INVARIANTS_v1.5
- GOVERNANCE_BOUNDARY_MAP_v1.6
- ARTIFACT_CONTRACTS_v3.0
- L2_MATHEMATICAL_INVARIANTS_v2.0
- L2_6_STATE_MACHINE_INVARIANTS_v3.0
- L2_7_METRIC_INVARIANTS_v2.1
- All active Layer Boundary Specs

---------------------------------------------------------------------
0. PURPOSE
---------------------------------------------------------------------

This document defines the formal integration contracts between layers.

It binds:

- Output guarantees of upstream layers
- Input assumptions of downstream layers
- Determinism propagation rules
- Freeze propagation rules
- Drift amplification semantics

Boundary Specs define internal structure.
Invariant Documents define truth surfaces.
Artifact Contracts define serialization.

This document defines cross-layer coupling law.

No layer may assume behavior not declared here.

---------------------------------------------------------------------
1. L2 → L2.6 CONTRACT
---------------------------------------------------------------------

Layer 2 produces:
RS_OUTPUT_L2

Guaranteed Properties:

1. float64 only
2. No NaN
3. No Infinity
4. Deterministic prefix ≤ freeze
5. Cross-asset isolation
6. Canonical timestamp alignment
7. Freeze-truncated output

L2.6 MAY assume:

- RS_t exists only where both ALT and BTC exist.
- RS prefix ≤ freeze is immutable.
- Alignment is correct and deterministic.

L2.6 MUST NOT:

- Recompute RS
- Re-align timestamps
- Mask upstream numeric drift
- Apply rounding tolerance to absorb changes

Numeric Cascade Rule:

If L2 numeric environment changes,
L2.6 output may change.
This is a constitutional numeric event,
not a defect.

---------------------------------------------------------------------
2. L2.6 → L2.7 CONTRACT
---------------------------------------------------------------------

Layer 2.6 produces:
STRUCTURAL_STATE_L2_6

Guaranteed Properties:

1. Explicit structural_state enum
2. No null structural_state
3. Deterministic single forward recursion
4. No repaint ≤ freeze
5. Deterministic swing flags
6. float64 OHLC
7. Canonical weekly aggregation

L2.7 MAY assume:

- structural_state[t] is authoritative
- swing flags are final
- prefix ≤ freeze immutable
- recursion is complete and non-ambiguous

L2.7 MUST NOT:

- Recompute swing logic
- Re-segment regime history
- Infer regime endpoints from future
- Modify structural_state

Regime Amplification Rule:

Small L2.6 structural shifts may cause
large L2.7 metric shifts.

This is permitted.
Masking is prohibited.

---------------------------------------------------------------------
3. L2.7 → L4B CONTRACT
---------------------------------------------------------------------

Layer 2.7 produces:
METRIC_OUTPUT_L2_7

Guaranteed Properties:

1. Metrics computed per asset
2. No cross-asset normalization
3. No percentile ranking
4. No NaN
5. float64 only
6. Deterministic prefix ≤ freeze
7. Accumulator policy declared

L4B MAY assume:

- Metrics are forward-causal
- Regime boundaries respected
- No hidden cross-sectional scaling
- Freeze stability propagated

L4B MUST NOT:

- Modify metric formulas
- Normalize metrics across assets
- Recompute regime logic

Cross-Section Independence Rule:

Cross-sectional ranking must use metric values
exactly as provided.

---------------------------------------------------------------------
4. L4B → L5 CONTRACT
---------------------------------------------------------------------

Layer 4B produces:
CTLE scores and CTLE percentile rank

Guaranteed Properties:

1. Deterministic sort order
2. Stable tie-break rule
3. Explicit percentile formula
4. CrossSectionInputHash embedded
5. float64 only
6. Freeze-stable prefix

L5 MAY assume:

- CTLE percentile rank is authoritative
- Cross-sectional determinism enforced
- Input universe snapshot declared
- CrossSectionInputHash valid

L5 MUST NOT:

- Re-rank CTLE percentile
- Redefine CTLE sort logic
- Modify CTLE freeze enforcement

---------------------------------------------------------------------
5. L2.7 + L4B → L5 CONSOLIDATION CONTRACT
---------------------------------------------------------------------

Layer 5 consolidates:

- quality_score
- structural_rank
- ctle_percentile_rank
- weight_configuration

Guaranteed by Upstream:

- All inputs deterministic
- Freeze-stable prefix
- No NaN
- float64
- Canonical date alignment

L5 MUST:

- Validate Σ weights == 1.0
- Use deterministic sort (value ASC, symbol ASC)
- Compute dominance_percentile explicitly
- Enforce no cross-run drift

L5 MUST NOT:

- Create new metrics
- Introduce hidden normalization
- Inject dynamic weight modification

---------------------------------------------------------------------
6. FREEZE PROPAGATION LAW
---------------------------------------------------------------------

Freeze stability must propagate downstream.

If prefix ≤ F is immutable in L2,
then:

L2.6 prefix ≤ F must be immutable.
L2.7 prefix ≤ F must be immutable.
L4B prefix ≤ F must be immutable.
L5 prefix ≤ F must be immutable.

Violation at any layer ≤ freeze:

→ Tier 1 Historical Immutability breach
→ Namespace lock
→ CI block

---------------------------------------------------------------------
7. DETERMINISM PROPAGATION LAW
---------------------------------------------------------------------

If determinism scope is identical:

- raw inputs
- freeze timestamp
- environment fingerprint
- code identity
- universe snapshot

Then:

All layers must produce bitwise identical artifacts.

Downstream layers may not introduce nondeterminism.

Parallel reduction permitted only if bitwise identical.

---------------------------------------------------------------------
8. DRIFT CLASSIFICATION
---------------------------------------------------------------------

Drift Types:

A. Numeric Drift (L2)
   Constitutional event
   Requires major version bump

B. Structural Drift (L2.6)
   Requires re-baseline
   Must not mask upstream change

C. Metric Drift (L2.7)
   Allowed if versioned
   Must not repaint ≤ freeze

D. Cross-Section Drift (L4B)
   Tier 1 if ≤ freeze affected

E. Ranking Drift (L5)
   Tier 1 if ≤ freeze affected

---------------------------------------------------------------------
9. VERSION PROPAGATION RULE
---------------------------------------------------------------------

If upstream layer requires major version bump:

All downstream layers must:

- Recompute artifacts
- Archive prior outputs
- Update lineage hashes
- Update cross-section input hash

Version changes propagate forward.

No silent inheritance permitted.

---------------------------------------------------------------------
10. CROSS-ASSET ISOLATION PROPAGATION
---------------------------------------------------------------------

Isolation must hold at every layer:

Change in Asset A must not alter:

- L2 output of Asset B
- L2.6 state of Asset B
- L2.7 metrics of Asset B

Only cross-asset layer is L4B and L5.

Cross-sectional layers must:

- Use canonical ordering
- Use deterministic tie-breaking
- Avoid OS-dependent iteration

---------------------------------------------------------------------
11. ACTIVATION REQUIREMENT
---------------------------------------------------------------------

Governance State = Active requires:

- All contracts satisfied
- All boundary specs implemented
- All invariants executable
- Determinism validated cross-environment
- Freeze propagation verified end-to-end
- CrossSectionInputHash validated

Without CROSS_LAYER_CONTRACT_MATRIX enforcement,
Active state cannot be declared.

---------------------------------------------------------------------
FINAL ASSERTION
---------------------------------------------------------------------

This matrix binds all layers into a single deterministic system.

It prevents:

- Hidden coupling
- Cross-layer mutation
- Freeze inconsistency
- Masked numeric drift
- Ranking reinterpretation

All future modifications must respect this contract.

END OF CROSS_LAYER_CONTRACT_MATRIX_v1.0