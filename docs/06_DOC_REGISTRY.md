# Canonical Documentation
Version: docs_v2.1
Generated: 2026-03-08

Sources:
- docs/
- contracts/

# 06. DOCUMENT REGISTRY

This registry defines the authority tiers for all documentation in the repository.

## Authority Tier Definitions

- **Tier 1 — Constitutional**: Highest authority. Defines system invariants and absolute constraints.
- **Tier 2 — Contractual**: Defines formal interface and artifact schemas.
- **Tier 3 — Canonical (v2)**: The primary entrypoint for interpretation and development.
- **Tier 4 — Implementation Docs**: Descriptive docs tied to specific code versions.
- **Tier 5 — Historical / Contextual**: Legacy context and secondary research notes.

## Registry

| Document | Tier | Status | Purpose |
| :--- | :--- | :--- | :--- |
| `docs_v2/02_GOVERNANCE_CONSTITUTION.md` | 1 | **Canonical** | System Invariants |
| `docs/governance/constitution/SYSTEM_INVARIANTS_v1.5.md` | 1 | Superseded | Original Constitutional Source |
| `docs_v2/04_ARTIFACT_CONTRACTS.md` | 2 | **Canonical** | Schema Authority |
| `docs/governance/artifact/ARTIFACT_CONTRACTS_v3.0.md` | 2 | Superseded | Original Contractual Source |
| `docs_v2/00_CONTEXT_ENTRYPOINT.md` | 3 | **Canonical** | AI Primary Entrypoint |
| `docs_v2/01_SYSTEM_OVERVIEW.md` | 3 | **Canonical** | System Intent |
| `docs_v2/03_PIPELINE_ARCHITECTURE.md` | 3 | **Canonical** | Execution Model |
| `docs_v2/05_OPERATIONAL_PROCEDURES.md` | 3 | **Canonical** | Runbooks |
| `docs_v2/07_DRIFT_REPORT.md` | 3 | **Canonical** | Implementation Divergence |
| `docs_v2/08_SYSTEM_GLOSSARY.md` | 3 | **Canonical** | Terminology |
| `context/SYSTEM_MAP.md` | 4 | Contextual | Implementation Map |
| `context/ARTIFACT_FLOW_MAP.md` | 4 | Contextual | Lineage Map |
| `docs/legacy/` | 5 | Obsolete | Historic documents (Do Not Use) |
