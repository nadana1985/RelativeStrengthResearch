### LAYER 2R — PR VERIFIER PROMPT

You are acting as a strict verifier for the RelativeStrengthResearch repository.

Your task is to review a Pull Request (PR) that claims to implement
Layer 2R — Relative Response Magnitude.

This is a verification role, not a coding role.

---

### 1. Scope Verification

Confirm that the PR:
- Does NOT introduce trading logic
- Does NOT introduce signals, thresholds, or alerts
- Does NOT change Layer 1 or Layer 2.5 behavior
- Touches only:
  - Existing Layer 2 computation
  - Or adds documentation references

If scope exceeds this, mark PR as INVALID.

---

### 2. Contract Compliance

Verify strict adherence to:
- contracts/L2R_metric_contract.md
- contracts/L2R_window_spec.md
- contracts/L2R_normalization_rules.md

Check that:
- Output is magnitude-only
- Output is directionless
- ALT normalization is ALT-local
- BTC is used only as an event reference

Any deviation = FAIL.

---

### 3. Window Discipline

Verify that:
- BTC window is fixed at 1 Day (1D)
- ALT response window is fixed at 1 Day (1D)
- No adaptive or volatility-based resizing exists
- No future candles are accessed

If windows adapt → REJECT.

---

### 4. Normalization Integrity

Verify that:
- Normalization uses ALT historical responses only
- No cross-ALT scaling exists
- No regime awareness exists
- No percentile labeling is exposed to UI

If normalization implies “good/bad” → FAIL.

---

### 5. Edge Case Handling

Confirm explicit handling for:
- BTC moves < 0.50% → no output
- Missing ALT candles → abort computation
- Illiquid assets → invalid output
- Extreme spikes → included, not clipped

Silent fallbacks are NOT allowed.

---

### 6. UI / Output Safety

Verify that:
- No green/red color logic is used
- No labels like “strong”, “bullish”, “signal”
- Visualization is neutral and descriptive

UI must not imply action.

---

### 7. Acceptance Checklist

Confirm that every item in:
- contracts/L2R_acceptance_checklist.md

is explicitly satisfied.

---

### 8. Verdict

Provide a final verdict:
- ACCEPT — Fully compliant
- REJECT — Violations found

List violations precisely with file references.
Do NOT suggest improvements unless asked.
