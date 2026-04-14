# Layer 5 – Implementation Handoff

## 1. Implementation Rules

- Input must use MultiIndex (date, symbol).
- Group by date for ranking.
- Use rank(method="min").
- Apply percentile formula exactly as defined.
- Enforce n == 1 → percentile = 50.
- Use frozen regime-weight table.
- Clip dominance_score to [0, 100].
- Do not mutate input DataFrame.

---

## 2. Required Tests

1. Determinism test (double-run hash match).
2. Subset expansion stability test.
3. Percentile numerical test.
4. Tie-case test.
5. n == 1 test.
6. Sparse-date ranking test.
7. Weight-table immutability test.

---

## 3. Integration Rules

Layer 5 must consume:
- Layer 2.6 outputs
- Layer 2.7 outputs
- CTLE outputs
- Optional Layer 4 outputs

Layer 5 must not:
- Access raw JSON
- Compute fractals
- Recompute CTLE
- Access Layer 2 internals

---

## 4. Determinism Guarantee

Identical input → identical dominance_score → identical structural_rank.

This must hold across reruns and universe scaling.
