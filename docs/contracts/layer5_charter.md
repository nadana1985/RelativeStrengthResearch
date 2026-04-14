# Layer 5 – Composite Structural Dominance Charter

## 1. Purpose

Layer 5 computes cross-sectional structural dominance across assets
by integrating:

- Layer 2.6 Structural Regime
- Layer 2.7 Regime Quality Metrics
- CTLE (Counter-Trend Leg Expansion)
- Optional Layer 4 Window Relative Strength

Layer 5 is:

- Cross-sectional
- Regime-aware
- Segment-aware
- Deterministic
- Sparse-date tolerant

Layer 5 is NOT:

- A signal generator
- A trading strategy
- A replacement for Layer 4
- A modifier of upstream layers

---

## 2. Architectural Position

Layer 2.6 → Structural Regime State
Layer 2.7 → Regime Quality
Layer 4   → Window Relative Strength
Layer 5   → Composite Structural Dominance
Layer 6   → Strategy / Allocation

Layer 5 consumes upstream layers.
It must not mutate them.

---

## 3. Scope

In Scope:
- Cross-sectional percentile ranking
- Regime-aware composite weighting
- Structural dominance scoring
- Sparse universe handling

Out of Scope:
- Portfolio allocation
- Trade execution logic
- Signal timing
- Predictive modeling

---

## 4. Time Ontology

Layer 5 operates on:

- Per-date cross-sectional ranking
- Structural segments (via Layer 2.6)
- Multi-asset universe

Layer 5 must not introduce new time models.

---

## 5. Design Philosophy

- Deterministic
- Fully explainable
- Cross-sectionally stable under scaling
- Robust to universe expansion
- Regime-aware but regime-agnostic in storage
