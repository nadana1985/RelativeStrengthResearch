# Canonical Documentation
Version: docs_v2.1
Generated: 2026-03-08

Sources:
- docs_v2/00_CONTEXT_ENTRYPOINT.md
- docs_v2/06_DOC_REGISTRY.md

# SYSTEM DOC MAP

Visualization of the canonical documentation layer (v2) and its relationship to system pillars.

## Documentation DAG

```mermaid
graph TD
    Entry[00. Context Entrypoint] --> Overview[01. System Overview]
    Entry --> Registry[06. Doc Registry]
    Entry --> Map[SYSTEM_DOC_MAP]
    
    Overview --> Constitution[02. Governance Constitution]
    Overview --> Architecture[03. Pipeline Architecture]
    Overview --> Glossary[08. System Glossary]
    
    Architecture --> Contracts[04. Artifact Contracts]
    Architecture --> Procedures[05. Operational Procedures]
    Architecture --> Runtime[Execution Map]
    Architecture --> Dependency[Dependency Analysis]
    
    Contracts --> Drift[07. Drift Report]
    Procedures --> Drift
    
    subgraph "Tier 1: Authority"
        Constitution
    end
    
    subgraph "Tier 2: Interface"
        Contracts
    end
    
    subgraph "Tier 3: Interpretation"
        Overview
        Architecture
        Procedures
        Drift
        Glossary
    end
```

## Quick Reference Links

1. **Governance State**: [02_GOVERNANCE_CONSTITUTION.md](file:///f:/RelativeStrengthResearch/docs_v2/02_GOVERNANCE_CONSTITUTION.md)
2. **Layer Schemes**: [04_ARTIFACT_CONTRACTS.md](file:///f:/RelativeStrengthResearch/docs_v2/04_ARTIFACT_CONTRACTS.md)
3. **Runbook**: [05_OPERATIONAL_PROCEDURES.md](file:///f:/RelativeStrengthResearch/docs_v2/05_OPERATIONAL_PROCEDURES.md)
4. **Glossary**: [08_SYSTEM_GLOSSARY.md](file:///f:/RelativeStrengthResearch/docs_v2/08_SYSTEM_GLOSSARY.md)
5. **Runtime Map**: [execution_map.md](file:///f:/RelativeStrengthResearch/docs_v2/execution_map.md)
6. **Dependency Map**: [dependency_analysis.md](file:///f:/RelativeStrengthResearch/docs_v2/dependency_analysis.md)
