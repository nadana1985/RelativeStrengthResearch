# Layer 4 — CTLE Execution Orchestration Specification
File: layer4_ctle_execution_orchestration_spec.md
Version: 1.0
Status: Orchestration Authority
Depends On:
    - layer4_ctle_research_spec_v1_1.md
    - layer4_ctle_implementation_contract.md
    - Layer 2.6 structural output

---

# 1. Purpose

This document defines:

- How Layer 4 CTLE is executed
- Execution order dependencies
- Data contracts between layers
- Idempotency requirements
- Failure isolation rules
- Production orchestration sequence

This is not a math document.
This is an execution architecture contract.

---

# 2. System Dependency Graph

Layer 1  →  1D Ingestion
Layer 2.6 → Weekly Structural State (BTC Only)
Layer 4  → CTLE Engine (Consumes Layer 2.6)

Layer 4 must never execute before Layer 2.6 completes successfully.

---

# 3. Execution Modes

CTLE must support three execution modes:

1. FULL_REBUILD
2. INCREMENTAL_UPDATE
3. SEGMENT_REBUILD

---

## 3.1 FULL_REBUILD

Use case:
- Initial build
- Regime model update
- Structural definition change

Procedure:

1. Clear output directory:
    data/derived/layer4_ctle/
2. Load entire Layer 2.6 structural state
3. Construct all eligible BEAR segments
4. Compute CTLE for all assets
5. Persist outputs

Must be deterministic.

---

## 3.2 INCREMENTAL_UPDATE

Use case:
- New daily data appended
- Structural state unchanged for past segments

Procedure:

1. Detect latest segment boundary
2. If current segment still open:
    - Recompute only that segment
3. If new segment formed:
    - Compute only new segment
4. Append results
5. Do not recompute historical segments

Historical immutability must be preserved.

---

## 3.3 SEGMENT_REBUILD

Use case:
- Validation rerun
- Targeted debugging

Input:
- segment_id

Procedure:
- Recompute only specified segment
- Overwrite only that segment's output

---

# 4. Idempotency Rule

Running the same execution twice with identical inputs must produce identical output files.

No randomness.
No time-based variability.

---

# 5. Segment Discovery Procedure

1. Load BTC weekly structural state.
2. Map weekly → daily.
3. Identify contiguous BEAR_* blocks.
4. Filter segments:
    segment_length ≥ 30.
5. Assign sequential segment_id.

Segment IDs must remain stable across incremental runs.

---

# 6. Asset Universe Handling

Universe must be defined externally.

CTLE must:

- Accept universe snapshot as input
- Not dynamically modify universe mid-segment
- Not introduce assets mid-segment if data missing at start

Universe freeze is required per segment.

---

# 7. Execution Logging Requirements

Each execution must log:

- Timestamp
- Mode
- Number of segments processed
- Number of assets evaluated
- Number of assets qualified per segment
- Execution duration

Logs stored under:

logs/layer4_ctle/

---

# 8. Failure Isolation

If an asset fails during segment computation:

- Log asset symbol
- Skip asset
- Continue execution

If segment computation fails:

- Abort segment
- Log failure
- Do not write partial segment output

---

# 9. Data Version Tagging

Each output file must contain metadata:

- layer4_version = 1.1
- layer2_6_version reference
- execution_mode
- execution_timestamp

Ensures auditability.

---

# 10. Production Readiness Requirements

Layer 4 cannot be marked production-ready unless:

- All validation protocols pass
- Robustness checklist executed
- Determinism verified
- Incremental mode tested

---

# 11. Execution Status

Orchestration Contract: Frozen
Ready for pipeline integration
