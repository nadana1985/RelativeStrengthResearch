# UX Contract — Layer 3 (Expected Behavior Deviation)

Status: AUTHORITATIVE  
Scope: Layer 3 ONLY  
Audience: UX / UI / Presentation Layer  
Blocking: YES

---

## Purpose

This document defines the mandatory UX and presentation rules
for **Layer 3 — Expected Behavior Deviation (EBD)**.

Its purpose is to ensure that Layer 3 outputs remain:
- Descriptive
- Non-actionable
- Non-predictive
- Non-directive

Any UX implementation that violates this contract
INVALIDATES the system.

---

## Layer 3 UX Intent (Non-Negotiable)

Layer 3 UX exists to help a human understand:

“How did this asset behave relative to expectations,
given the BTC environment at that time?”

Layer 3 UX does NOT exist to:
- Recommend assets
- Highlight opportunities
- Suggest trades
- Signal timing
- Induce action

If a user can reasonably infer “what to do next”,
the UX is in violation.

---

## Authorized Layer 3 Outputs

UX may present ONLY the following Layer 3 outputs:

- Behavioral classification label  
  (e.g., Survivor, Accumulator, Composed, Leader, Elite_RS)

- Optional explanatory text describing:
  - BTC environment
  - Observed historical behavior
  - Expectation deviation

All content MUST be historical and contextual.

---

## Forbidden UX Content (Critical)

UX MUST NOT display:

- Buy / Sell / Hold language
- Entry or exit implications
- Arrows, emojis, or icons implying upside
- “Best”, “Top”, “Strongest”, “Bullish” wording
- Rankings implying desirability
- Scores framed as opportunity metrics
- Probabilities or confidence of future movement

Any of the above is an automatic rejection.

---

## Label Semantics (Strict)

Layer 3 labels MUST be treated as:

- Descriptive categories
- Historical observations
- Contextual explanations

Layer 3 labels MUST NOT be framed as:
- Signals
- Ratings
- Recommendations
- Warnings
- Alerts

Example (ACCEPTABLE):
> “This asset is classified as **Accumulator** during BTC_FLAT conditions.”

Example (INVALID):
> “This asset is a strong Accumulator and may outperform.”

---

## Presentation Rules

UX MUST ensure that:

- Layer 3 labels are visually neutral
- No color implies gain or loss
- No ordering implies preference
- No emphasis implies urgency

Sorting by:
- Symbol
- Time
- Alphabetical order

is permitted.

Sorting by:
- “Strength”
- “Opportunity”
- “Performance potential”

is NOT permitted.

---

## Dependency Visibility

If shown, UX MUST clearly indicate:

- BTC environment label (from Layer 2.5)
- Observation window

This reinforces context and prevents misinterpretation.

---

## Isolation from Other Layers

UX MUST NOT:

- Combine Layer 3 labels with execution-oriented metrics
- Overlay Layer 3 outputs on price charts as signals
- Blend Layer 3 labels into scanners or alerts

Layer 3 must remain informational, not operational.

---

## Time Safety

UX MUST ensure that:

- Outputs remain meaningful when viewed years later
- No language implies immediacy
- No phrasing implies “now”, “soon”, or “about to”

Layer 3 is timeless by design.

---

## Auditability Requirement

A reviewer must be able to confirm that:

- Every Layer 3 label maps to a historical window
- Every explanation references BTC context
- No UX element suggests future advantage

If intent is ambiguous, the UX fails.

---

## Conflict Resolution

In case of conflict, the following order applies:

1. Project Charter
2. Metric Contract
3. Layer 3 — Expected Behavior Deviation Contract
4. Layer 3 Acceptance Checklist
5. This UX Contract
6. UX Implementation (loses)

Assumptions are not permitted.

---

## Final Enforcement

Any UX that makes Layer 3 appear actionable,
predictive, or prescriptive
is considered a contract violation
and MUST be corrected before release.

---

End of UX Contract — Layer 3 (EBD)
