# L2_6_BOUNDARY_SPEC_v1.0

Layer: STRUCTURAL_STATE_L2_6  
Tier: 1 — Recursive Structural Boundary  
Status: Binding (v2 Target Architecture)  

Authoritative References:
- L2_6_STATE_MACHINE_INVARIANTS_v3.0
- ARTIFACT_CONTRACTS_v3.0
- SYSTEM_INVARIANTS_v1.5

---------------------------------------------------------------------

0. PURPOSE

Layer 2.6 transforms weekly OHLC + RS into structural_state.

It is a recursive state machine.

It is NOT:
- A signal generator
- A ranking engine
- A cross-asset analyzer
- A smoothing engine

It is a deterministic structural classifier.

---------------------------------------------------------------------

1. ARCHITECTURAL DOMAINS

1.1 CORE (Recursive Engine)

Directory:
src_v2/layer2_6/core/

Responsibilities:
- Swing detection (positional index only)
- Event classification
- Transition matrix lookup
- Single forward recursive pass

Core must:
- Use explicit immutable TransitionMatrix
- Validate totality at initialization
- Reject missing state transitions
- Operate per-asset only

Core must NOT:
- Use Pandas rolling()
- Use label slicing
- Use time-based indexing
- Use cross-asset state

---------------------------------------------------------------------

1.2 WEEKLY AGGREGATION DOMAIN

Directory:
src_v2/layer2_6/runtime/

Responsibilities:
- Deterministic weekly OHLC construction
- Freeze-bound truncation
- Canonical date sorting
- Integer index re-mapping

Weekly bars must be constructed explicitly:
open = first daily open
high = max daily high
low = min daily low
close = last daily close

No implicit resampling permitted.

---------------------------------------------------------------------

1.3 ENFORCEMENT DOMAIN

Directory:
src_v2/layer2_6/enforcement/

Must validate:
- Transition matrix totality
- No null structural_state
- Prefix freeze stability
- Deterministic index ordering
- No backward pass execution

Failure → ConstitutionalViolation

---------------------------------------------------------------------

1.4 ARTIFACT DOMAIN

Directory:
src_v2/layer2_6/artifact/

Must:
- Enforce artifact serialization rules per ARTIFACT_CONTRACTS_v3.0.

---------------------------------------------------------------------

2. PROHIBITED BEHAVIOR

- Dynamic mutation of TransitionMatrix
- Implicit transition default branch
- Multi-pass recursion
- Regime re-segmentation
- Backward smoothing
- Cross-asset contamination

---------------------------------------------------------------------

3. RECURSIVE DISCIPLINE

structural_state[i] =
    TransitionMatrix[structural_state[i-1]][event[i]]

Single forward pass only.

---------------------------------------------------------------------

4. FREEZE CONTRACT

Swing confirmation window must compute
using data up to freeze_index + N.

Rows > freeze_index truncated before artifact write.

Prefix SHA must remain identical.

---------------------------------------------------------------------

5. DECLARATION

Layer 2.6 is a deterministic recursive structural engine.

It amplifies upstream drift but must never mask it.

END OF L2_6_BOUNDARY_SPEC_v1.0