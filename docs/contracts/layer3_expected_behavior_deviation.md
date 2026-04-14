# Layer 3 — Expected Behavior Deviation (EBD)

## Status
Authoritative Contract
Core Pipeline Layer
Non-Predictive / Descriptive Only

---

## Purpose

Layer 3 exists to interpret asset behavior *relative to expectations*
set by the prevailing BTC environment.

It answers one question only:

“Did this asset behave stronger or weaker than expected,
given what BTC was doing at that time?”

Layer 3 does NOT predict future price movement.
Layer 3 does NOT generate trading signals.
Layer 3 does NOT imply timing or action.

---

## Inputs (Read-Only)

Layer 3 consumes outputs from earlier layers only.

1. BTC Environment Label  
   Source: Layer 2.5  
   Examples (non-exhaustive):
   - BTC_FALLING
   - BTC_FLAT
   - BTC_CHOPPY
   - BTC_WEAK_UPTREND
   - BTC_STRONG_WITH_DOMINANCE

2. Asset Relative Strength Metrics  
   Source: Layer 2R  
   Examples:
   - Relative reaction magnitude vs BTC
   - Directional persistence
   - Stability vs volatility
   (Exact metric definitions remain owned by Layer 2R)

Layer 3 MUST NOT recompute or alter upstream metrics.

---

## Core Principle

For every BTC environment, there exists an *expected* ALT behavior.

Layer 3 compares:
EXPECTED behavior  vs  OBSERVED behavior

Any meaningful deviation is classified.

---

## Canonical Expectation Map

The following expectations are normative and fixed:

BTC_FALLING:
- Expected ALT behavior: Underperform BTC / continue weakness

BTC_FLAT:
- Expected ALT behavior: Drift lower / decay / low interest

BTC_CHOPPY:
- Expected ALT behavior: Lose structure / get whipsawed

BTC_WEAK_UPTREND:
- Expected ALT behavior: Lag BTC / mild participation

BTC_STRONG_WITH_DOMINANCE:
- Expected ALT behavior: Bleed vs BTC / capital outflow

---

## Behavioral Classification (Outputs)

Layer 3 outputs a **behavioral classification tag**.

These tags are descriptive labels, not rankings or signals.

Canonical examples:

- Survivor  
  ALT stabilizes or bases during BTC_FALLING

- Accumulator  
  ALT shows accumulation during BTC_FLAT

- Composed  
  ALT holds structure during BTC_CHOPPY

- Leader  
  ALT outperforms during BTC_WEAK_UPTREND

- Elite_RS  
  ALT gains relative strength during BTC_STRONG_WITH_DOMINANCE

The exact tag set MAY expand, but:
- Tags MUST remain descriptive
- Tags MUST NOT imply actionability

---

## Output Constraints

Layer 3 outputs MUST:
- Be asset-local
- Be window-bounded
- Be historically descriptive
- Contain no forecasts
- Contain no buy/sell semantics
- Contain no ranking intended for execution

Layer 3 outputs MAY be used for:
- Research
- Historical analysis
- Market structure understanding
- UX explanation

---

## Explicit Non-Goals

Layer 3 explicitly does NOT:
- Identify entry points
- Identify exits
- Predict breakouts
- Rank assets by “best opportunity”
- Replace human judgment

Any interpretation beyond classification
is outside the scope of this system.

---

## Relationship to Other Layers

- Layer 2R measures *how strong* an asset reacted.
- Layer 2.5 provides *BTC context*.
- Layer 3 explains *why that behavior is meaningful*.

Layer 3 MUST NOT exist without Layers 2R and 2.5.

---

## Acceptance Criteria

Layer 3 is considered correctly implemented if:

- Removing BTC context breaks its logic
- Removing Layer 2R metrics breaks its logic
- No output can be mistaken for a trade signal
- Outputs remain stable under re-labeling of assets
- Historical behavior is explainable post-facto

---

## Versioning

This contract defines the first valid implementation
of Layer 3 in the core system.

Any prior usage of the term “Layer 3”
outside this definition is deprecated.
