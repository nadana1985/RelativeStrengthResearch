# Layer 2 Output Validation Rules

Layer: 2 — ALT vs BTC  
Purpose: Define how Layer 2 outputs are judged

These rules are used during acceptance and future audits.

---

## 1. Schema Validation

Each output file MUST:

- Match `layer2_output_schema.md` exactly
- Contain no extra fields
- Use correct data types
- Use ISO-8601 UTC timestamps

Schema failure = automatic rejection.

---

## 2. Determinism Validation

Validation steps:

1. Run Layer 2 computation twice
2. Compare output files byte-for-byte
3. Verify checksums match

Any mismatch = failure.

---

## 3. Sensitivity Validation

### BTC Sensitivity Test
- Modify BTC input slightly
- Verify ALL ALT outputs change accordingly

### ALT Isolation Test
- Modify one ALT input
- Verify ONLY that ALT’s output changes

Failure indicates cross-asset leakage.

---

## 4. Window Validation

- Windows must be identical across assets
- Missing data must invalidate the window
- No interpolation or padding allowed

---

## 5. Semantic Validation

Outputs MUST NOT contain:

- Strategy intent
- Directional labels
- Timing semantics
- Ranking language

Validation is semantic, not just structural.

---

## 6. Validation Evidence Required

Antigravity must submit:

- Sample outputs
- Checksum report
- Notes on any dropped windows

Evidence does NOT change rules.
