# L2_7_BOUNDARY_SPEC_v1.0

Layer: METRIC_OUTPUT_L2_7  
Tier: 2 — Regime Quality Boundary  
Status: Binding (v2 Target Architecture)  

Authoritative References:
- L2_7_METRIC_INVARIANTS_v2.1
- ARTIFACT_CONTRACTS_v3.0

---------------------------------------------------------------------

0. PURPOSE

Layer 2.7 computes regime quality metrics conditional on structural_state.

It is interpretive.
It is path-dependent.
It is NOT cross-sectional.

---------------------------------------------------------------------

1. ARCHITECTURAL DOMAINS

1.1 CORE (Metric Engine)

Directory:
src_v2/layer2_7/core/

Responsibilities:
- Compute compression_score
- Compute exhaustion_score
- Compute strength_score
- Compute quality_score

Core must:
- Operate per asset
- Use structural_state[t] as authoritative
- Use only historical data ≤ t

---------------------------------------------------------------------

1.2 ACCUMULATOR POLICY

Each metric must declare:

- REGIME_SCOPED
- CONTINUOUS

Policy must be:
- Explicit in code
- Embedded in sidecar
- Versioned

Implicit carryover prohibited.

---------------------------------------------------------------------

1.3 ENFORCEMENT DOMAIN

Directory:
src_v2/layer2_7/enforcement/

Must validate:
- No NaN
- No cross-asset normalization
- Prefix freeze stability
- Regime boundary reset correctness
- Accumulator baseline initialization rule declared

---------------------------------------------------------------------

1.4 ARTIFACT DOMAIN

Directory:
src_v2/layer2_7/artifact/

Must enforce:
- Artifact serialization rules per ARTIFACT_CONTRACTS_v3.0.
- Sensitivity bound reference (L2_7_SENSITIVITY_BOUND_REGISTRY_v1.0).

---------------------------------------------------------------------

2. PROHIBITED BEHAVIOR

- Percentile ranking
- Universe normalization
- Retroactive regime adjustment
- Forward window computation
- Carry-forward when inactive

---------------------------------------------------------------------

3. FREEZE CONTRACT

If freeze occurs mid-regime:
- Accumulators truncate cleanly
- No pattern completion beyond freeze

---------------------------------------------------------------------

4. DECLARATION

Layer 2.7 is advisory.
It may evolve.
But must remain deterministic and freeze-stable.

END OF L2_7_BOUNDARY_SPEC_v1.0