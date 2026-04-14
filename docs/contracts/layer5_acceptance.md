# Layer 5 – Acceptance Criteria

Layer 5 is accepted only if all checks pass.

---

## 1. Determinism

- Double-run hash comparison must match exactly.
- Subset stability: expanding universe must not alter prior subset results.

---

## 2. Percentile Validation

- Validate rank(method="min") behavior.
- Validate percentile formula numerically.
- Validate n == 1 returns 50.
- Validate tie-case deterministic output.

---

## 3. Regime Weight Validation

- Validate weights sum to 1.0 for each regime.
- Validate correct weight mapping per regime.
- Validate no runtime weight mutation.

---

## 4. Sparse-Date Validation

- Validate ranking works with n < 5.
- Validate universe_size equals count of non-null dominance_score per date.
- Validate no forward fill or trimming occurs.

---

## 5. Dispersion Validation

- dominance_score variance > 0 in active regimes.
- No percentile collapse under scaling.
- No excessive neutral clustering in active regimes.

---

## 6. Structural Integrity

- No mutation of upstream layers.
- No cross-layer data modification.
- Output schema matches layer5_output_schema.md exactly.
