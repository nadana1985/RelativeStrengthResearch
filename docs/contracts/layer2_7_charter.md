# Layer 2.7 – Regime Quality Layer Charter

## 1. Purpose

Layer 2.7 evaluates the internal structural quality of the regime defined by Layer 2.6.

It measures:
- Regime strength
- Regime deterioration
- Breakout efficiency
- Continuation cleanliness


Layer 2.7 does NOT:
- Define regime states
- Trigger regime transitions
- Use cross-asset data
- Emit trading signals

It strictly evaluates structural quality within a single asset.

---

## 2. Architectural Position

Layer 2.6 → Defines structural regime  
Layer 2.7 → Evaluates regime quality  
Layer 4   → Cross-asset dominance  
Layer 5   → Strategy layer  

Layer 2.7 depends on Layer 2.6 but never modifies it.

---

## 3. Scope

In Scope:
- Bull acceleration quality scoring
- Distribution deterioration detection
- Volatility compression → expansion evaluation

Out of Scope:
- Relative strength
- Portfolio allocation
- Signal generation
- Machine learning models

---

## 4. Design Philosophy

- Deterministic
- Testable
- Structurally explainable
- Modular
- Non-predictive

---

## 5. Versioning

Layer 2.7 must remain modular.
Each submetric may evolve without breaking the output schema.
