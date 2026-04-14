# L5_BOUNDARY_SPEC_v1.0

Layer: FINAL_RANKING_L5  
Tier: 1 — Final Composite Boundary  
Status: Binding (v2 Target Architecture)

Authoritative References:
- ARTIFACT_CONTRACTS_v3.0
- SYSTEM_INVARIANTS_v1.5

---------------------------------------------------------------------

0. PURPOSE

Layer 5 aggregates:

- L2.7 quality metrics
- L4B CTLE scores
- Structural ranking components

It produces final dominance_percentile.

---------------------------------------------------------------------

1. ARCHITECTURAL DOMAINS

1.1 CORE (Composite Engine)

Directory:
src_v2/layer5/core/

Responsibilities:
- Apply weight configuration
- Compute weighted composite
- Compute dominance_percentile

Must:
- Validate Σ weights == 1.0
- Use deterministic sort
- Use explicit percentile formula:
  P = count_below / N * 100

No Pandas implicit rank.

---------------------------------------------------------------------

1.2 CONFIGURATION GOVERNANCE

Weight config must:
- Be versioned
- Be embedded in artifact metadata
- Be included in code identity hash

Silent weight modification prohibited.

---------------------------------------------------------------------

1.3 ENFORCEMENT DOMAIN

Directory:
src_v2/layer5/enforcement/

Must validate:
- No NaN
- No null percentile
- Deterministic ordering
- Cross-section stability
- Prefix freeze consistency

---------------------------------------------------------------------

1.4 ARTIFACT DOMAIN

Directory:
src_v2/layer5/artifact/

Must enforce:
- Artifact serialization rules per ARTIFACT_CONTRACTS_v3.0.
- Cross-section input hash embed (Layer 5 specific).

---------------------------------------------------------------------

2. PROHIBITED BEHAVIOR

- Implicit sorting
- Hidden normalization
- Dynamic weight injection
- Cross-layer mutation

---------------------------------------------------------------------

3. DECLARATION

Layer 5 is the final deterministic aggregation boundary.

It must remain economically interpretable and governance-sealed.

END OF L5_BOUNDARY_SPEC_v1.0