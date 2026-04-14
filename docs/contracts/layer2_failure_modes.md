# Layer 2 Failure Modes

## Data Failures
- Missing BTC candles
- Timestamp misalignment
- Partial window coverage

---

## Design Failures
- Mixing strength and timing
- Introducing implicit signals
- Cross-asset contamination

---

## Process Failures
- Implementing without acceptance sign-off
- Silent formula changes
- Output schema drift

---

## Sub-Metric Failure Delegation

Layer 2 sub-metrics may introduce additional failure modes.

Such failure modes:
- MUST be documented in sub-metric contracts
- MUST block downstream layers if violated

Layer 2R failure conditions are defined in:
- L2R_failure_modes.md

Any failure must block downstream layers.
