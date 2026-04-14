# Canonical Documentation
Version: docs_v2.1
Generated: 2026-03-08

Sources:
- docs/governance/artifact/ARTIFACT_CONTRACTS_v3.0.md
- context/DATA_CONTRACTS.md
- f:\RelativeStrengthResearch\data\derived\

# 07. DRIFT REPORT

This document tracks known discrepancies between the **Contractual Target** (Authority) and the **Actual Implementation** (Reality).

## Drift Severity Definitions

| Severity | Meaning |
| :--- | :--- |
| **CRITICAL** | Blocks execution or causes immediate mathematical failure (e.g. wrong entrypoint). |
| **HIGH** | Breaks deterministic validation or causes incorrect data parsing (e.g. format mismatch). |
| **MEDIUM** | Structural discrepancy that does not immediately break runtime but violates contracts. |
| **LOW** | Minor metadata or naming discrepancy with no functional impact. |

## Summary Table

| Drift Type | Artifact / Component | Severity | Description |
| :--- | :--- | :--- | :--- |
| **FORMAT_DRIFT** | `L2.6 Structural State` | **HIGH** | Contract mandates **Parquet**; Implementation produces **JSON**. |
| **FORMAT_DRIFT** | `L2.7 Metric Output` | **HIGH** | Contract mandates **Parquet**; Implementation produces **JSON**. |
| **EXECUTION_DRIFT** | `Legacy root scripts` | **CRITICAL** | Potential use of incorrect pipeline entrypoints. |
| **PATH_DRIFT** | `L4B CTLE` | Resolved | No current discrepancy. |
| **SCHEMA_DRIFT** | `L2 RS Output` | Resolved | No current discrepancy. |
| **BEHAVIOR_DRIFT** | `L5 Ranking Logic` | **HIGH** | L5 rankings (e.g. ACMUSDT) do not match 7-day L1 price expansion (e.g. BELUSDT). |

## Detailed Drift Analysis

### 1. FORMAT_DRIFT: Layer 2.6 & 2.7 JSON vs Parquet
- **Contractual Target**: [04_ARTIFACT_CONTRACTS.md](file:///f:/RelativeStrengthResearch/docs_v2/04_ARTIFACT_CONTRACTS.md) (Tier 2) requires Parquet with Snappy compression.
- **Current Observation**: `data/derived/layer2_6/` and `data/derived/layer2_7/` contain thousands of `.json` files.
- **Risk**: AI agents may attempt to read these artifacts using `pd.read_parquet`, resulting in immediate runtime failure.
- **Action**: Corrective work in `src_v2/layer2/pipeline.py` is required to align implementation with the Artifact Contract.

### 2. EXECUTION_DRIFT: Orphaned Entrypoints
- **Status**: Under Audit.
- **Observation**: Some older scripts in root directory may still reference `data/processed/` (Legacy).
- **Safe Path**: Always use [05_OPERATIONAL_PROCEDURES.md](file:///f:/RelativeStrengthResearch/docs_v2/05_OPERATIONAL_PROCEDURES.md) for execution entrypoints.

### 3. BEHAVIOR_DRIFT: L5 Ranking vs L1 Expansion
- **Observation**: Cross-reference check on 2025-03-03 showed `ACMUSDT` ranked #1 (99.57 pct) despite having negative 7-day relative strength (expansion < 1.0). Conversely, `BELUSDT` had 1.20x expansion but was ranked lower (#5).
- **Hypothesis**: The Layer 5 `composite_score` logic may be over-weighting L2.6 `structural_rank` or L2.7 `quality_score` at the expense of L4B `ctle_score` (momentum).
- **Action**: Audit the `score_fusion` parameters in `src_v2/layer5/fusion_engine.py` (if exists) or equivalent logic.
