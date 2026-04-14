# Canonical Documentation
Version: docs_v2.1
Generated: 2026-03-08

Sources:
- docs/governance/constitution/SYSTEM_INVARIANTS_v1.5.md
- context/SYSTEM_MAP.md

# 08. SYSTEM GLOSSARY

Definitions of core concepts and terminology used throughout the research pipeline.

## Governance & Integrity

### Artifact Lineage
The cryptographic trace of an artifact's origin, including upstream hashes, code identity, and environment fingerprint.

### SIAP Snapshot
**System Integrity Attestation Protocol**. A content-addressable document recording the state of all production artifacts, registries, and the execution environment at a specific point in time.

### Freeze Timestamp
The atomic point in time behind which all data is historically immutable. Any modification to data with `ts <= freeze_timestamp` is a constitutional violation.

### L0-G (Governance Gate)
The pre-execution controller that validates the system's "right to run" by checking code identity and registry status.

### Governance Registry
The authoritative, versioned JSON artifact containing the system's configuration, universe definition, and activation status.

## Pipeline & Execution

### Deterministic Execution Scope
The set of all bitwise-identical inputs (code, configurations, data) required to produce reproducible outputs.

### Cross-Sectional Ranking
A transformation that compares all symbols in the active universe at a specific timestamp to generate percentile-based metrics.

### Intra-Period Inference
The prohibited use of data from "within" a time resolution unit (e.g., using high/low from a day that has not closed) before the timestamp is finalized.

### Artifact Contract
The authoritative schema definition for a specific layer's output, specifying format, column order, and nullability constraints.

### Drift
A verified discrepancy between a Documentation/Contract definition and the actual Implementation/Code state.
