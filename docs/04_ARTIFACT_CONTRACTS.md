# Canonical Documentation
Version: docs_v2.1
Generated: 2026-03-08

Sources:
- docs/governance/artifact/ARTIFACT_CONTRACTS_v3.0.md
- context/DATA_CONTRACTS.md

# 04. ARTIFACT CONTRACTS

This document defines the authoritative schemas and serialization requirements for all production artifacts.

> [!IMPORTANT]
> **Contractual Target Enforcement**: This document specifies the **Target State** for all artifacts. Any discrepancy between this document and the actual file system is considered high-severity **Drift** and must be reported in [07_DRIFT_REPORT.md](file:///f:/RelativeStrengthResearch/docs_v2/07_DRIFT_REPORT.md).

## Global Rules

- **Canonical JSON**: `sort_keys=True`, `separators=(",", ":")`, UTF-8, no trailing whitespace.
- **Canonical Parquet**: Snappy compression, fixed column order, `float64` only, writer metadata stripped, row ordering preserved.
- **Timestamps**: `int64`, UTC, Milliseconds.

## Layer-Specific Contracts

### ARTIFACT: RAW_INGESTION_L1
- **Format**: JSON
- **Path**: `data/raw_production/`
- **Fields**: `symbol`, `interval`, `data` (list of `ts, open, high, low, close, volume`).
- **Constraint**: Strictly sorted by `ts` ascending. Prefix must match frozen state.

### ARTIFACT: RS_OUTPUT_L2
- **Format**: JSON
- **Path**: `data/derived/layer2/`
- **Fields**: `symbol`, `rs_curve` (list of `ts, val`), `validity_status`, `flags`.

### ARTIFACT: STRUCTURAL_STATE_L2_6 (Target)
- **Format**: **Parquet** (Required)
- **Path**: `data/derived/layer2_6/`
- **Columns**: `date`, `open`, `high`, `low`, `close`, `structural_state`, `swing_high_flag`, `swing_low_flag`.
- **Constraint**: No nulls in `structural_state`.

### ARTIFACT: METRIC_OUTPUT_L2_7 (Target)
- **Format**: **Parquet** (Required)
- **Path**: `data/derived/layer2_7/`
- **Columns**: `date`, `compression_score`, `exhaustion_score`, `strength_score`, `quality_score`.

### ARTIFACT: CTLE_L4B
- **Format**: Parquet
- **Path**: `data/derived/layer5_ctle/`
- **Columns**: `date`, `symbol`, `ctle_score`, `ctle_percentile_rank`.

### ARTIFACT: FINAL_RANKING_L5
- **Format**: Parquet
- **Path**: `data/derived/layer5/`
- **Columns**: `ctle_percentile_rank`, `date`, `dominance_percentile`, `quality_score`, `structural_rank`, `symbol`.
- **Constraint**: No nulls in percentile fields.
