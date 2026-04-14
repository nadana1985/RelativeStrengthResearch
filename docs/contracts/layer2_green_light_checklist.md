# Layer 2 — Green Light to Code Checklist

Layer: 2 — ALT vs BTC Relative Strength  
Purpose: Decide if implementation may begin  
Decision Type: BINARY (GO / NO-GO)

This checklist must be completed BEFORE any Layer 2 code is written.

---

## 1. Document Readiness (All Required)

The following documents MUST exist and be frozen:

- [ ] layer2_charter.md
- [ ] layer2_metric_contract.md
- [ ] layer2_invariants.md
- [ ] layer2_failure_modes.md
- [ ] layer2_output_schema.md
- [ ] layer2_implementation_handoff.md
- [ ] layer2_acceptance.md
- [ ] layer2_validation_rules.md
- [ ] release_gate_update_layer2.md

If ANY item is missing → NO-GO.

---

## 2. Scope Confirmation (Hard Gate)

Confirm the following statements are TRUE:

- [ ] Layer 2 measures relative behavior only
- [ ] No trading, timing, or predictive intent
- [ ] BTC is the sole reference asset
- [ ] Layer 2.5 remains BLOCKED
- [ ] Layer 3 remains BLOCKED

If ANY statement is false → NO-GO.

---

## 3. Authority Confirmation

- Design Authority (ChatGPT) confirmed
- Implementation Authority (Antigravity) confirmed
- Acceptance Authority separated from coder

If authority is unclear → NO-GO.

---

## 4. Data Boundary Confirmation

- [ ] Inputs limited to `data/raw/*`
- [ ] Outputs limited to `data/derived/layer2/`
- [ ] No experiment or UI dependency

Boundary breach → NO-GO.

---

## 5. Risk Acknowledgement

Antigravity explicitly acknowledges:

- [ ] No formula changes without approval
- [ ] No schema drift
- [ ] No downstream layer assumptions
- [ ] Violations cause automatic rejection

No acknowledgement → NO-GO.

---

## 6. Final Decision

Green Light Status: ⬜ GO / ⬜ NO-GO  

Decision Date: __________  
Authorized By: ChatGPT  
Notes (optional): ____________________________

---

## Enforcement Rule

If code is written before GO is checked,
the implementation is INVALID by default.
