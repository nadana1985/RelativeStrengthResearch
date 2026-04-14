# L2_BOUNDARY_SPEC_v1.0

Layer: RS_OUTPUT_L2  
Tier: 1 — Numeric Boundary Layer  
Status: Binding (Transitional until Governance State = Active)  
Supersedes: None  

Authoritative References:
- SYSTEM_INVARIANTS_v1.5
- L2_MATHEMATICAL_INVARIANTS_v2.0
- L2_SCHEMA_v4.0
- ARTIFACT_CONTRACTS_v3.0

---------------------------------------------------------------------

0. PURPOSE

This document defines the structural boundary of Layer 2.

Layer 2 is a Numeric Boundary Module.

It is not an orchestration script.
It is not an I/O script.
It is not a freeze governance authority.

Layer 2 produces mathematically rigorous relative strength outputs
under strict determinism and freeze discipline.

---------------------------------------------------------------------

1. ARCHITECTURAL SEPARATION

Layer 2 must be partitioned into the following domains:

1.1 CORE (Pure Math Domain)
Directory:
src/layer2/core/

Responsibilities:
- Compute R_t = ALT_t / BTC_t
- Compute r_t = ln(R_t / R_{t-1})
- Operate only on float64 numpy arrays
- No file I/O
- No freeze logic
- No JSON serialization
- No registry access
- No environment inspection
- No logging

Core must expose:

compute_rs(alt_array, btc_array) -> rs_array

No other side effects permitted.

---------------------------------------------------------------------

1.2 RUNTIME DOMAIN

Directory:
src/layer2/runtime/

Responsibilities:
- Timestamp alignment
- BTC alignment enforcement
- Freeze truncation
- Index normalization
- Environment guard invocation

Runtime may:
- Read governance registry
- Read freeze timestamp
- Enforce canonical time index

Runtime must:
- Pass pre-truncated aligned arrays to core
- Never embed math logic
- Never alter rs results post-core except for deterministic validation

---------------------------------------------------------------------

1.3 ENFORCEMENT DOMAIN

Directory:
src/layer2/enforcement/

Responsibilities:
- Execute all mathematical invariants
- Execute prefix freeze validation
- Execute dtype validation
- Execute no-lookahead validation
- Execute cross-asset isolation validation

Invariant enforcement must occur before artifact write.

Failure of any invariant:
→ Raise ConstitutionalViolation
→ Abort artifact emission

---------------------------------------------------------------------

1.4 ARTIFACT DOMAIN

Directory:
src/layer2/artifact/

Responsibilities:
- Delegate generic serialization, naming, and metadata formatting to ARTIFACT_CONTRACTS_v3.0.

Artifact domain must not:
- Recompute values
- Apply rounding transformations
- Inject dynamic fields

---------------------------------------------------------------------

2. PROHIBITED CROSS-DOMAIN BEHAVIOR

The following are forbidden:

- Freeze logic inside core
- Serialization inside core
- Environment checks inside core
- Rounding policy inside artifact domain
- Runtime mutation of rs values
- Post-hoc smoothing
- Forward-looking validation
- Cross-asset state sharing

Violation constitutes Tier 1 breach.

---------------------------------------------------------------------

3. FREEZE INTERACTION CONTRACT

Freeze enforcement must occur in runtime before core invocation.

Core must remain freeze-agnostic.

Freeze timestamp must originate from Governance Registry,
not local JSON file reads.

Freeze cutoff must be passed as deterministic index bound.

---------------------------------------------------------------------

4. NUMERIC IMMUTABILITY PRINCIPLE

Once rs_array is returned from core:

- It must not be modified.
- It must not be normalized.
- It must not be reindexed.
- It must not be aggregated.

Any transformation post-core invalidates mathematical invariants.

---------------------------------------------------------------------

5. ARTIFACT EMISSION RULE

Layer 2 may emit artifact ONLY IF:

- All invariants pass
- Environment guard passes
- Freeze validation passes
- Schema validation passes
- Content-addressable SHA computed
- Sidecar constructed
- Governance metadata embedded

Otherwise artifact must not be written.

---------------------------------------------------------------------

6. EXECUTION AUTHORITY

Layer 2 must be executed only via registered execution entrypoint
defined in Governance Registry.

Direct script execution is prohibited in production mode.

---------------------------------------------------------------------

7. VERSION GOVERNANCE

Modification of:

- Core math
- Alignment rules
- Freeze truncation logic
- Rounding policy
- Serialization contract
- Determinism enforcement

Requires version increment and registry update.

---------------------------------------------------------------------

8. DECLARATION

Layer 2 is a Numeric Boundary Module.

It exists to produce mathematically stable,
freeze-bound, deterministic relative strength artifacts.

Any attempt to extend Layer 2 beyond this scope
is governance drift.

END OF L2_BOUNDARY_SPEC_v1.0