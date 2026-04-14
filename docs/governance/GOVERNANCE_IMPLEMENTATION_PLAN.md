# Governance Implementation Plan

This plan defines how governance rules and invariants are enforced in the codebase.

## 1. Universe Registry Creation
**Task**: Create the initial `governance/universe_registry.json`.
**Details**: Define the explicit active dates (`start_date`, `end_date`) for all validated symbols. The registry acts as the single source of truth for symbol eligibility.

## 2. Cross-Layer Universe Guard
**Task**: Implement `UniverseGuard` module in `src_v2/system_integrity/universe_guard.py`.
**Details**: 
- Inject a hook in the pipeline orchestrator before generating downstream layers.
- Check that the output dimensions match the expected `U(t)` universe.
- If an expected symbol drops out computation without a registry rule, **abort execution** and emit a `UniverseCollapseIncident`.

## 3. Artifact Metadata Sidecars
**Task**: Standardize `.meta.json` artifact sidecars across L2 to L5.
**Details**:
- Implement a unified context writer that pairs `.parquet` or `.json` generation with a strictly formatted `.meta.json`.
- Enforce required metadata: `symbol`, `layer`, `timestamp_utc`, `code_identity_hash`, `upstream_dependency_hashes`, `row_count`.
- Make sidecar presence mandatory prior to downstream reads.

## 4. Replay Validator Update
**Task**: Refactor `replay_validator.py` universe inference.
**Details**:
- Stop dynamically inferring the expected replay universe by scanning `data/derived/layer5`.
- Read the expected universe for the validation window directly from `universe_registry.json`.
- Missing target files must trigger a validation failure instead of silent skips.

## 5. Deterministic Ordering Fixes
**Task**: Audit and patch static sorting issues.
**Details**:
- Fix `list(set(btc_dict.keys()) & set(a_dict.keys()))` in `audit_layer4.py` and similar places by replacing them with deterministic sorted lists.
- Enforce insertion order for legacy structures.
