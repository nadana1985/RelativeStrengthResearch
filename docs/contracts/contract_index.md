# RelativeStrengthResearch — Contract Index

Status: FROZEN  
Version: v1.3.0
Effective Date: 2026-02-18
Amendment: Constitutional Consistency Repair

---

## Authoritative Contracts

The following documents define binding system behavior.
If any implementation, UX, or output contradicts these documents,
the implementation or output is INVALID.

1. project_charter.md
2. metric_contract.md
3. layer2_5_environment_definition.md
4. layer3_expected_behavior_deviation.md
5. ux_contract.md
6. ux_contract_layer3_ebd.md
7. failure_mode_playbook.md
8. implementation_precode_checklist.md
9. implementation_handoff_layer3_ebd.md
10. release_acceptance_layer3_ebd.md
11. red_team_review.md

---

## Precedence Order

In case of conflict, documents earlier in this list take priority.

1. Project Charter
2. Metric Contract
3. Layer 2.5 — BTC Environment Definition
4. Layer 3 — Expected Behavior Deviation (EBD)
5. Failure Mode Playbook
6. UX Contract
7. Implementation Handoff
8. Release Acceptance
9. Red Team Review

---

## Intermediate Layers

### Layer 2.5 — BTC Environment Segmentation

Layer 2.5 is the SOLE provider of BTC context
for downstream layers.

It emits exactly one field:

btc_environment_label

Layer 3 MUST NOT infer, derive, or reinterpret
BTC environments independently.

Authoritative documents:
- layer2_5_environment_definition.md
- layer2_5_implementation_handoff.md
- layer2_5_acceptance.md
- layer2_5_green_light_checklist.md

---

## Core Interpretive Layer

### Layer 3 — Expected Behavior Deviation (EBD)

Layer 3 is **DEPRECATED** and **FROZEN**.
It is NOT an active interpretive layer.
Refer to `SYSTEM_STATE_v1.2.md` for current authority.

It consumes:
- Layer 2R outputs (ALT relative behavior)
- Layer 2.5 btc_environment_label (BTC context)

No other BTC context source is permitted.

---

## Change Control

Any change to system behavior requires ALL of the following:
- A new or updated contract
- An explicit update to this Contract Index
- A version bump
- Explicit approval

No implicit changes are permitted.

---

## Experimental / Deprecated (Non-Core)

> NOTE: Old Layer 3 clustering artifacts remain experimental
> and MUST NOT influence the core pipeline.

---

## Green Light

With this file present, implementation is authorized
only for contracts listed as Authoritative above.

---

_End of Contract Index_
