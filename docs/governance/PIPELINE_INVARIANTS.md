# Pipeline Invariants

This document defines the permanent system invariants required to maintain determinism, data integrity, and reproducibility within the pipeline.

## 1. Universe Consistency Invariant
**Definition**: The set of symbols processed for a given timestamp must be strictly equal across all foundational and intermediate computation layers (L2, L2.6, L2.7, L4B).
**Violation Detection Method**: Set equality check of `U_Lx(t)` sets extracted from artifacts.
**Enforcement Location**: Orchestrator pre-flight checks and `src_v2/system_integrity/universe_guard.py`.

## 2. Schema Stability Invariant
**Definition**: The structure, data types, and column order of generated artifacts must strictly match the expected layer schemas without drift.
**Violation Detection Method**: DataFrame schema validation against predefined `pandera` schemas or column lists before serialization.
**Enforcement Location**: Layer output writers and pipeline orchestrator validations.

## 3. Artifact Lineage Invariant
**Definition**: Every computational artifact must traceably link to the exact source data, code version, and upstream dependencies used to generate it via a metadata sidecar.
**Violation Detection Method**: Checking for the existence of `.meta.json` sidecars containing required keys (`timestamp_utc`, `code_identity_hash`, `upstream_dependency_hashes`).
**Enforcement Location**: Pipeline execution graph resolver and SIAP snapshot generator.

## 4. Deterministic Ordering Invariant
**Definition**: Set conversions, dictionary iterations, and groupby operations must not introduce non-deterministic sorting capable of changing upstream hashes.
**Violation Detection Method**: Static code analysis preventing unordered structures (`dict.items()`, `set()`) without explicit `.sort()` or strictly ordered structures.
**Enforcement Location**: CI/CD static checks and mandatory code reviews.

## 5. Replay Reproducibility Invariant
**Definition**: Executing the pipeline on frozen historical data using the same governed codebase must yield byte-for-byte identical output hashes for all derived artifacts.
**Violation Detection Method**: Check output artifact hashes against the baseline hashes defined in the governance snapshot.
**Enforcement Location**: `src_v2/system_integrity/replay_validator.py`.

## 6. Cross-Sectional Ranking Validity
**Definition**: Rank-based transformations (like CTLE or Dominance Percentile) must operate on a complete bounded cross-section derived dynamically from the universe registry for validity.
**Violation Detection Method**: Cross-section size assertion against the active universe set `U(t)`.
**Enforcement Location**: Layer 5 Composite Computation entrypoint.
