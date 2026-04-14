# Layer 3 Acceptance Checklist — Expected Behavior Deviation (EBD)

Status: REQUIRED FOR IMPLEMENTATION  
Applies To: All Layer 3 (EBD) logic, outputs, and UX  
Blocking: YES

---

## Purpose

This checklist defines the non-negotiable acceptance conditions
for Layer 3 — Expected Behavior Deviation (EBD).

Layer 3 MUST pass every item in this checklist
before it is considered valid, correct, or releasable.

Failure of any single item INVALIDATES the implementation.

---

## A. Scope & Question Integrity

☐ Layer 3 answers ONLY the following question:

   “Did this asset behave stronger or weaker than expected,
    given what BTC was doing at the time?”

☐ Layer 3 does NOT answer:
   - What will happen next
   - What should be bought or sold
   - When to enter or exit
   - Which asset is “best”

☐ Layer 3 contains no logic unrelated to expectation vs observation.

---

## B. Input Dependencies (Strict)

☐ Layer 3 consumes BTC environment labels ONLY from Layer 2.5.

☐ Layer 3 consumes relative strength metrics ONLY from Layer 2R.

☐ Layer 3 does NOT:
   - Recompute BTC regimes
   - Modify Layer 2R outputs
   - Introduce new strength calculations
   - Import raw OHLCV data directly

☐ Removing Layer 2.5 breaks Layer 3 functionality.

☐ Removing Layer 2R breaks Layer 3 functionality.

(If either removal does NOT break Layer 3, it is invalid.)

---

## C. Expectation Mapping Integrity

☐ For every BTC environment, an explicit expected ALT behavior exists.

☐ The canonical expectation map is respected:

   - BTC_FALLING
     Expected: ALT underperformance / continued weakness

   - BTC_FLAT
     Expected: ALT drift / decay / inactivity

   - BTC_CHOPPY
     Expected: ALT loss of structure / whipsaw

   - BTC_WEAK_UPTREND
     Expected: ALT lagging BTC

   - BTC_STRONG_WITH_DOMINANCE
     Expected: ALT relative weakness vs BTC

☐ No BTC environment is interpreted dynamically or subjectively.

☐ Expectation rules are fixed and documented, not learned.

---

## D. Deviation Logic Validity

☐ Layer 3 explicitly compares:
   EXPECTED behavior vs OBSERVED behavior.

☐ Deviation is detectable, explainable, and deterministic.

☐ Two analysts reviewing the same data
   would reach the same classification.

☐ There is no probabilistic or predictive scoring.

---

## E. Output Constraints (Critical)

☐ Layer 3 outputs ONLY descriptive behavioral classifications.

☐ Output examples (non-exhaustive):
   - Survivor
   - Accumulator
   - Composed
   - Leader
   - Elite_RS

☐ Outputs are:
   - Asset-local
   - Window-bounded
   - Historical
   - Non-ranked for execution

☐ Outputs do NOT include:
   - Buy / Sell language
   - Scores implying attractiveness
   - Confidence or probability of future movement
   - Timing language

☐ Outputs remain valid if viewed years later.

---

## F. Non-Prediction Enforcement

☐ Layer 3 cannot be used to infer future price movement
   without introducing logic external to this system.

☐ No output sentence can be rephrased into a trade instruction.

☐ Any wording that implies future advantage INVALIDATES the output.

---

## G. UX & Presentation Safety

☐ UX labels match contract terminology exactly.

☐ UX does NOT:
   - Sort assets by desirability
   - Highlight “best” assets
   - Emphasize upside potential
   - Suggest user action

☐ Layer 3 classifications are presented as observations,
   not recommendations.

☐ Removing all numeric values does NOT change the meaning
   of Layer 3 labels.

---

## H. Isolation from Deprecated Layer 3

☐ No clustering, grouping, or pattern similarity logic exists in Layer 3.

☐ No code or document from the deprecated “Old Layer 3”
   is referenced or reused.

☐ The term “Layer 3” is used ONLY for Expected Behavior Deviation.

---

## I. Auditability & Reproducibility

☐ Given the same inputs, Layer 3 always produces the same output.

☐ All classification decisions can be traced back to:
   - BTC environment label
   - Observed relative behavior

☐ There is no hidden state, memory, or adaptive behavior.

---

## J. Contract Compliance

☐ Implementation conforms to:
   - layer3_expected_behavior_deviation.md
   - metric_contract.md
   - project_charter.md

☐ Any conflict is resolved in favor of contracts,
   not code or UX.

---

## Acceptance Declaration

Layer 3 — Expected Behavior Deviation is ACCEPTED only if
ALL checklist items above are satisfied.

Unchecked items constitute a HARD BLOCK on release.

---

End of Layer 3 Acceptance Checklist
