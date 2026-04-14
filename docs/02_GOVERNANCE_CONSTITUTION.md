# Canonical Documentation
Version: docs_v2.1
Generated: 2026-03-08

Sources:
- docs/governance/constitution/SYSTEM_INVARIANTS_v1.5.md
- docs/governance/constitution/GOVERNANCE_BOUNDARY_MAP_v1.7.md

# 02. GOVERNANCE CONSTITUTION

This document defines the technical and organizational invariants that ensure system integrity.

## Implementation Authority Rule

> [!IMPORTANT]
> In the event of conflicting information, the following hierarchy of authority applies:
> **Contracts > Code > Documentation**
> 1. **Contracts**: The formal definitions in `contracts/` and `governance/registry/`.
> 2. **Code**: The actual execution logic in `src_v2/`.
> 3. **Documentation**: Interpretative layers like `docs_v2/`.

## Core Invariants

### 1. Determinism Invariant
Execution under identical context (code, registry, data window) must produce bitwise-identical artifacts.

### 2. Historical Immutability (Freeze)
Data with `timestamp <= freeze_timestamp` must remain immutable. Overwrites or deletions within this window are prohibited without a formal version increment and lineage branch.

### 3. No Lookahead Invariant
Computation at time `t` may only use data with `timestamp <= t`. Intra-period inference is forbidden.

### 4. Cross-Sectional Stability
Universe-wide rankings at date `D` must not change across executions for a fixed cross-section definition.

### 5. Schema Freeze Invariant
Artifact schemas are immutable and version-controlled. Any change to field names, types, or ordering requires a schema version increment.

### 6. Pipeline Universe Consistency
The set of active symbols (Universe) must remain identical across all foundational and aggregation layers (`L2`, `L2.6`, `L2.7`, `L4B`, `L5`).

## Governance State Model

- **Transitional**: Pre-activation state. Determinism and freeze rules are enforced but the validity flag is aspirational.
- **Active**: Post-activation state. All invariants are binding. Any violation invalidates production artifacts and results in an automatic execution halt.
- **Deprecated**: Superseded or invalidated state.
