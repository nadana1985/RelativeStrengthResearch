# SEMANTIC MUTATION DECLARATION L2 CHAIN v1.0

**Scope:** Layer 2.6 and Layer 2.7
**Classification:** Semantic Mutation Event
**Date:** [Resolved via Constitutional Authority Update]

## 1. Description of L2.6 Repaint Flaw
The previous Layer 2.6 architecture (`v1.x`) utilized a symmetric swing detection logic (`window = highs[i-N : i+N+1]`). This introduced an inherent violation of system determinism known as the structural repaint flaw, where provisional states could be retroactively altered when future bars were appended, thus breaching the freeze boundary invariant. 

## 2. Description of L2.7 Masking Flaw
The previous Layer 2.7 metric architecture (`v1.0` / `v2.1`) failed to effectively propagate structural state shifts due to the lack of an additive structural term. This resulted in structural masking, where significant shifts in L2.6 could be smoothed or completely muted in the L2.7 `quality_score`.

## 3. Architectural Correction

### Layer 2.6 Resolution
- **Strict Backward-Causal Confirmation:** Swing detection now uses a strictly causal surface `x[t-N] = max(x[t-2N], ..., x[t])`.
- **Structural Timestamp Authority:** structural_state[t] is formally declared as the *confirmation time*, not candidate time.
- **Non-Repaint Guarantee:** Explicitly prohibits provisional states. `state_new(i) = state_old(i) ∀ i ≤ F` is now a mathematically verified invariant.

### Layer 2.7 Resolution
- **Explicit Structural Event Injection:** `quality_score` must now be formed as `Q_t = Q_base(t) + gamma * I_t`, ensuring strict propagation of any structural regime shift.
- **Monotonic Propagation Guarantee:** If `structural_state` flips at time `t`, then `Q_t ≠ Q_base(t)`. Masking is constitutionally prohibited.

## 4. Version Increments
- **L2.6 Structural Architecture:** `v1.1` -> `v2.0`
- **L2.6 State Machine Invariants:** `v3.0` -> `v4.0`
- **L2.7 Metric Formal Surfaces:** `v1.0` -> `v1.1`
- **L2.7 Metric Invariants:** `v2.1` -> `v2.2`
- **L2.7 Sensitivity Bound Registry:** `v1.0` -> `v1.1`

## 5. Backward Compatibility & Re-baselining
**L2.6 v2.0 is NOT backward-compatible with v1.x structural history.**
**L2.7 v1.1 alters regime propagation semantics.**
All historical artifacts generated under previous versions are deprecated. No silent carryover is allowed. Full artifact re-baselining is strictly required.

## 6. CI Re-validation Requirement
CI validation suites must be entirely refreshed to capture the new deterministic indices and drift parameters.

## 7. Downstream L4/L5 Impact Analysis
Any downstream consumer (Layer 4/5) consuming `STRUCTURAL_STATE_L2_6` or `METRIC_OUTPUT_L2_7` must re-consume the updated, structurally sound artifacts resulting from the re-baselining.

Authority precedes execution. No implementation is permitted until this document is sealed.
