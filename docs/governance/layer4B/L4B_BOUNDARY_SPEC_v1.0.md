# L4B_BOUNDARY_SPEC_v1.0

Layer: CTLE_L4B  
Tier: 1 — Cross-Section Deterministic Aggregator  
Status: Binding (v2 Target Architecture)

Authoritative References:
- ARTIFACT_CONTRACTS_v3.0
- SYSTEM_INVARIANTS_v1.5

---------------------------------------------------------------------

0. PURPOSE

Layer 4B performs cross-sectional CTLE computation.

It is the first cross-asset layer.

It must be strictly deterministic.

---------------------------------------------------------------------

1. ARCHITECTURAL DOMAINS

1.1 CORE (CTLE Engine)

Directory:
src_v2/layer4b/core/

Responsibilities:
- Detect divergence conditions
- Compute ctle_score
- Compute ctle_percentile_rank

Must:
- Use deterministic sort
- Use stable tie-breaking
- Use explicit percentile formula:
  P = count_below / N * 100

No Pandas implicit ranking allowed.

---------------------------------------------------------------------

1.2 CROSS-SECTION INPUT HASH

Must compute:

CrossSectionInputHash =
  hash(universe_snapshot,
       freeze_timestamp,
       metric_version,
       structural_version,
       canonical_time_index)

Embed in artifact metadata.

---------------------------------------------------------------------

1.3 ENFORCEMENT DOMAIN

Directory:
src_v2/layer4b/enforcement/

Must validate:
- Deterministic sort order
- Stable tie-break
- No NaN
- Cross-section input hash correctness

---------------------------------------------------------------------

1.4 ARTIFACT DOMAIN

Directory:
src_v2/layer4b/artifact/

Must:
- Enforce artifact serialization rules per ARTIFACT_CONTRACTS_v3.0.

---------------------------------------------------------------------

2. PROHIBITED BEHAVIOR

- Implicit ranking
- OS-dependent ordering
- Randomized tie-breaking
- Cross-run nondeterministic iteration

---------------------------------------------------------------------

3. DECLARATION

Layer 4B defines deterministic cross-sectional structure.

It must remain bitwise identical under identical determinism scope.

END OF L4B_BOUNDARY_SPEC_v1.0