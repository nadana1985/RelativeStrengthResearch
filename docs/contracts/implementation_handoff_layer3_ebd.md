# Implementation Handoff — Layer 3 (Expected Behavior Deviation)

Status: AUTHORITATIVE  
Scope: Layer 3 ONLY  
Audience: Engineering / Implementation  
Blocking: YES

---

## Purpose

This document defines the exact implementation boundaries
for **Layer 3 — Expected Behavior Deviation (EBD)**.

It exists to ensure that Layer 3 is implemented:
- Correctly
- Deterministically
- Non-predictively
- Without semantic drift

This document applies ONLY to Layer 3.
It does not override global implementation rules or checklists.

---

## Layer 3 Intent (Non-Negotiable)

Layer 3 exists to **classify historical asset behavior**
relative to **expectations defined by BTC context**.

Layer 3 answers ONLY:

“Did this asset behave stronger or weaker than expected,
given what BTC was doing at the time?”

Layer 3 does NOT:
- Predict future price
- Suggest actions
- Identify opportunities
- Rank assets for execution
- Provide timing guidance

Any implementation enabling the above is INVALID.

---

## Authorized Dependencies (Read-Only)

Layer 3 may consume ONLY the following inputs:

1. BTC Environment Labels  
   Source: Layer 2.5

2. Relative Strength Metrics  
   Source: Layer 2R

Layer 3 MUST NOT:
- Access raw OHLCV
- Recompute BTC regimes
- Modify Layer 2R outputs
- Introduce new metrics
- Introduce learned or adaptive logic

If Layer 3 functions without Layer 2R or Layer 2.5,
the implementation is invalid.

---

## Canonical Expectation Logic (Fixed)

The following expectation map is **mandatory and fixed**.

Implementation MUST encode these expectations exactly.

- BTC_FALLING  
  Expected ALT behavior:
  - Underperformance
  - Continued weakness
  - Failure to trend upward

- BTC_FLAT  
  Expected ALT behavior:
  - Drift
  - Decay
  - Low participation

- BTC_CHOPPY  
  Expected ALT behavior:
  - Loss of structure
  - Whipsaw
  - Inconsistent direction

- BTC_WEAK_UPTREND  
  Expected ALT behavior:
  - Lagging BTC
  - Mild participation only

- BTC_STRONG_WITH_DOMINANCE  
  Expected ALT behavior:
  - Relative weakness vs BTC
  - Capital outflow from ALTs

These expectations are:
- Not learned
- Not optimized
- Not configurable at runtime

---

## Deviation Detection

Layer 3 MUST explicitly compare:

EXPECTED behavior  
vs  
OBSERVED behavior (from Layer 2R)

Deviation logic MUST be:
- Deterministic
- Explainable
- Repeatable
- Window-bounded

No probabilistic scoring is permitted.

Two independent reviewers must reach the same classification
when given the same inputs.

---

## Authorized Outputs

Layer 3 outputs MUST be **descriptive classifications only**.

Canonical examples:
- Survivor
- Accumulator
- Composed
- Leader
- Elite_RS

Rules:
- One asset → one window → one classification
- No ranking for execution
- No numeric score intended for trading
- No implication of future performance

Optional descriptive text is allowed,
but it must remain historical and non-predictive.

---

## Explicitly Forbidden Logic

Layer 3 MUST NOT include:

- Pattern clustering
- Similarity grouping
- Shape-based classification
- Cross-asset comparison
- Machine learning
- Adaptive thresholds
- Forecasting logic

Any reuse of deprecated “Old Layer 3” logic
is a hard violation.

---

## UX Enforcement (Layer 3)

Engineering MUST ensure that any UX:

- Uses contract-approved labels only
- Presents outputs as observations
- Avoids highlighting “best” assets
- Avoids sorting by desirability
- Avoids future-oriented language

If UX makes Layer 3 outputs appear actionable,
the implementation is INVALID.

---

## Validation Requirements

Before acceptance, implementation MUST demonstrate:

- Removing Layer 2R breaks Layer 3
- Removing Layer 2.5 breaks Layer 3
- Identical inputs produce identical outputs
- No output sentence can be interpreted as a trade signal

Failure of any validation blocks release.

---

## Authority & Conflict Resolution

In case of conflict, the following order applies:

1. Project Charter
2. Metric Contract
3. Layer 3 — Expected Behavior Deviation Contract
4. This Implementation Handoff
5. Code (loses)

Engineering must escalate conflicts.
Assumptions are not permitted.

---

## Final Authorization

Implementation of Layer 3 is authorized
ONLY within the boundaries defined above.

Any change requires:
- A new or updated contract
- Contract index update
- Explicit approval

---

End of Layer 3 Implementation Handoff
