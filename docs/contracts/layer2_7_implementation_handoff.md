# Layer 2.7 – Implementation Handoff

## 1. Development Rules

- Do not modify Layer 2.6.
- Use only historical OHLCV data.
- Maintain modular submetric functions.
- Enforce strict normalization.

---

## 2. Testing Requirements

- Unit tests for each submetric.
- Determinism verification.
- Edge case testing:
  - Low volatility assets
  - Illiquid assets
  - Parabolic moves

---

## 3. Integration Rules

- Layer 2.7 must consume Layer 2.6 output.
- Layer 4 must consume Layer 2.7 output but never vice versa.
- Strategy layer must treat Layer 2.7 as advisory only.

---

## 4. Deployment Rules

- Version tag required.
- Schema freeze before release.
- Regression test before production.
