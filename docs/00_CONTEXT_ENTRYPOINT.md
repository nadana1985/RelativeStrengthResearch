# Canonical Documentation
Version: docs_v2.1
Generated: 2026-03-08

Sources:
- docs/SYSTEM_MAP.md
- context/SYSTEM_MAP.md
- context/ARTIFACT_FLOW_MAP.md

# 00. CONTEXT ENTRYPOINT

This is the primary entrypoint for AI-assisted development and architectural inference.

## AI Scope Restriction

> [!IMPORTANT]
> AI agents must treat `docs_v2/` as the **primary and exclusive** documentation source for architectural reasoning.
> Other documentation folders (`docs/`, `contracts/`, `context/`) may contain historical, superseded, or inconsistent information and must **not** be used for inference unless explicitly referenced by a canonical document in `docs_v2/`.

## AI Reading Sequence

For agents building initial context, the recommended reading order is:
1. [01_SYSTEM_OVERVIEW.md](file:///f:/RelativeStrengthResearch/docs_v2/01_SYSTEM_OVERVIEW.md) (Context)
2. [02_GOVERNANCE_CONSTITUTION.md](file:///f:/RelativeStrengthResearch/docs_v2/02_GOVERNANCE_CONSTITUTION.md) (Authority)
3. [03_PIPELINE_ARCHITECTURE.md](file:///f:/RelativeStrengthResearch/docs_v2/03_PIPELINE_ARCHITECTURE.md) (Execution)
4. [04_ARTIFACT_CONTRACTS.md](file:///f:/RelativeStrengthResearch/docs_v2/04_ARTIFACT_CONTRACTS.md) (Interface)
5. [05_OPERATIONAL_PROCEDURES.md](file:///f:/RelativeStrengthResearch/docs_v2/05_OPERATIONAL_PROCEDURES.md) (Operations)
6. [08_SYSTEM_GLOSSARY.md](file:///f:/RelativeStrengthResearch/docs_v2/08_SYSTEM_GLOSSARY.md) (Definitions)

## Source of Truth Map

| Query Type | Canonical File |
| :--- | :--- |
| **System Purpose & Vision** | [01_SYSTEM_OVERVIEW.md](file:///f:/RelativeStrengthResearch/docs_v2/01_SYSTEM_OVERVIEW.md) |
| **Governing Rules & Invariants** | [02_GOVERNANCE_CONSTITUTION.md](file:///f:/RelativeStrengthResearch/docs_v2/02_GOVERNANCE_CONSTITUTION.md) |
| **Execution Flow & Layers** | [03_PIPELINE_ARCHITECTURE.md](file:///f:/RelativeStrengthResearch/docs_v2/03_PIPELINE_ARCHITECTURE.md) |
| **Data Schemas & Contracts** | [04_ARTIFACT_CONTRACTS.md](file:///f:/RelativeStrengthResearch/docs_v2/04_ARTIFACT_CONTRACTS.md) |
| **Running the Pipeline** | [05_OPERATIONAL_PROCEDURES.md](file:///f:/RelativeStrengthResearch/docs_v2/05_OPERATIONAL_PROCEDURES.md) |
| **Document Authority Tiers** | [06_DOC_REGISTRY.md](file:///f:/RelativeStrengthResearch/docs_v2/06_DOC_REGISTRY.md) |
| **Implementation Drift** | [07_DRIFT_REPORT.md](file:///f:/RelativeStrengthResearch/docs_v2/07_DRIFT_REPORT.md) |
| **Terminology & Definitions** | [08_SYSTEM_GLOSSARY.md](file:///f:/RelativeStrengthResearch/docs_v2/08_SYSTEM_GLOSSARY.md) |
| **Layer Dependency Map** | [dependency_analysis.md](file:///f:/RelativeStrengthResearch/docs_v2/dependency_analysis.md) |
| **Runtime Pipeline Map** | [execution_map.md](file:///f:/RelativeStrengthResearch/docs_v2/execution_map.md) |
| **Architecture Visualization** | [SYSTEM_DOC_MAP.md](file:///f:/RelativeStrengthResearch/docs_v2/SYSTEM_DOC_MAP.md) |

## Implementation Authority

If documentation conflicts with implementation, the following hierarchy applies:
**Contracts > Code > Documentation**
