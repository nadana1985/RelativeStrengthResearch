# Implementation Handoff — Layer 2.5 (BTC Environment Segmentation)

Layer: 2.5 — BTC Environment Segmentation  
Status: AUTHORIZED FOR IMPLEMENTATION (subject to Green Light)  
Dependency: BTC OHLCV (Historical, Window-Bounded)

This is a STRICT IMPLEMENTATION task.
No design decisions are open.

---

## 1. Objective (Do Not Reinterpret)

Implement Layer 2.5 to classify the **BTC market environment**
for each historical window.

Layer 2.5 answers ONE question only:

“What was BTC doing during this window?”

It does NOT answer:
- How strong any ALT is
- When ALTs move
- What to trade
- What comes next

---

## 2. Mandatory Dependencies (Hard Gate)

You MUST use:
- BTC OHLCV data only
- Explicit window configuration

You MUST NOT:
- Use ALT behavior for interpretation
- Recompute Layer 2R metrics
- Depend on Layer 3 logic
- Use future or real-time data

BTC is the **sole subject** of Layer 2.5.

---

## 3. Allowed Inputs

You MAY read from:
- data/raw/BTCUSDT.json
- window configuration files

You MAY NOT read from:
- data/raw/*ALT*.json
- data/derived/layer2/*
- data/derived/layer2r/*
- experiments/*
- UI layers

Violation = automatic rejection.

---

## 4. Canonical Output (Mandatory)

You MUST write outputs to:

data/derived/layer2_5/

Each window MUST emit exactly ONE field:

btc_environment_label

Allowed values (closed set):

- BTC_FALLING
- BTC_FLAT
- BTC_CHOPPY
- BTC_WEAK_UPTREND
- BTC_STRONG_WITH_DOMINANCE

No other labels are permitted.

Legacy fields such as `btc_direction`
are deprecated and MUST NOT be used downstream.

---

## 5. Core Concept (Non-Negotiable)

BTC environment classification is based on:

- Direction (trend / slope)
- Volatility (range expansion vs compression)
- Market texture (trend vs chop)
- Relative dominance proxy (if available)

These internal measures:
- MUST be deterministic
- MUST be window-bounded
- MUST NOT be exposed downstream

Layer 2.5 emits ONLY the final environment label.

---

## 6. Computation Rules (Strict)

You MUST:
- Use the same windowing logic across all BTC evaluations
- Classify each window independently
- Document thresholds explicitly
- Produce identical outputs on re-run

You MUST NOT:
- Predict future BTC behavior
- Smooth or optimize labels
- Adapt thresholds dynamically
- Learn from downstream layers

---

## 7. Output Semantics (Hard Boundary)

Layer 2.5 outputs MUST:
- Be descriptive only
- Contain no timing, strength, or trading semantics
- Be safe for downstream interpretation

If output can be read as “what to do”,
the implementation is INVALID.

---

## 8. Determinism & Validation

Before submission, you MUST provide:

- Two independent runs with identical outputs
- Checksum manifest
- Evidence that changing BTC data changes labels
- Evidence that ALT data does NOT affect labels

Validation will be performed using:
- layer2_5_acceptance.md
- layer2_5_green_light_checklist.md

---

## 9. Submission Package

Submit ALL of the following:

1. Code changes
2. Sample output files
3. Checksum manifest
4. Short implementation notes (WHAT was done, not WHY)

Do NOT submit:
- Strategy ideas
- Requests to loosen constraints
- Downstream interpretations

---

## 10. Authority Reminder

- Design Authority: ChatGPT
- Implementation Authority: Antigravity
- Acceptance Authority: ChatGPT

Layer 3 remains BLOCKED until Layer 2.5 is ACCEPTED.

---

## 11. Final Warning (Read Carefully)

If Layer 2.5 answers:
“When should I trade”
→ REJECTED

If Layer 2.5 answers:
“What will BTC do next”
→ REJECTED

If Layer 2.5 answers:
“What environment was BTC in”
→ ACCEPTABLE

Implement exactly what is specified.
