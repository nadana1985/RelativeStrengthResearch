# Pipeline Dependency Analysis
Version: docs_v2.1
Generated: 2026-03-08

Sources:
- src_v2/layer*/orchestrator_entry.py
- src_v2/layer5/run_layer5_production.py
- governance/governance_registry.json

## 1. Layer Dependency Table

| Layer | Input Artifacts (Reads) | Output Artifacts (Writes) | Primary Upstream |
| :--- | :--- | :--- | :--- |
| **LAYER1** | Binance API (OHLCV) | `data/raw_production/` | None (Root) |
| **LAYER2** | `data/raw_production/` | `data/derived/layer2/` | LAYER1 |
| **LAYER2_6** | `data/raw_production/` | `data/derived/layer2_6/` | LAYER1 |
| **LAYER2_7** | `data/raw_production/`, `layer2_6/` | `data/derived/layer2_7/` | LAYER1, LAYER2_6 |
| **LAYER4B** | `raw_production/`, `layer2/`, `layer2_6/`, `layer2_7/` | `data/derived/layer5_ctle/` | LAYER1, LAYER2, LAYER2_6, LAYER2_7 |
| **LAYER5** | `layer2_6/`, `layer2_7/`, `layer5_ctle/` | `data/derived/layer5/` | LAYER2_6, LAYER2_7, LAYER4B |

## 2. Artifact Read/Write Map

- **L1 (Ingest)**: Writes raw symbol JSON.
- **L2 (RS Analysis)**: Reads L1; Writes RS curve JSON.
- **L2.6 (Structure)**: Reads L1; Writes structural state JSON.
- **L2.7 (Metrics)**: Reads L1 & L2.6; Writes technical scores JSON.
- **L4B (CTLE)**: Reads L1, L2, L2.6 & L2.7; Writes cross-sectional Parquet.
- **L5 (Ranking)**: Reads L2.6, L2.7 & L4B; Writes final ranking Parquet.

## 3. Mermaid Dependency Graph

```mermaid
graph TD
    L1[Layer 1: Raw Ingest] --> L2[Layer 2: RS Analysis]
    L1 --> L2.6[Layer 2.6: Structural State]
    L1 --> L2.7[Layer 2.7: Metrics]
    L2.6 --> L2.7
    
    L1 --> L4B[Layer 4B: CTLE]
    L2 --> L4B
    L2.6 --> L4B
    L2.7 --> L4B
    
    L2.6 --> L5[Layer 5: Final Ranking]
    L2.7 --> L5
    L4B --> L5
```

## 4. Execution Order Verification

The implementation-derived dependencies were compared against the execution order in `governance_registry.json`.

**Registry Order**:
`LAYER1` → `LAYER2` → `LAYER2_6` → `LAYER2_7` → `LAYER4B` → `LAYER5`

**Verification Results**:
- **Topological Validity**: Passed. The registry order is a valid topological sort of the derived DAG.
- **Mismatches**: None. All upstream artifacts are generated before their subsequent consumption.

## 5. Notes on Unexpected Dependencies

- **Direct L1 Consumption**: Many downstream layers (`L2`, `L2.6`, `L2.7`, `L4B`) read from `data/raw_production/` directly rather than relying on an intermediate normalized layer. This ensures maximum fidelity to the source data.
- **Parallel Refinement**: `L2` and `L2.6` operate as parallel branches from `L1`.
- **L5 Overlap**: `L5` reads `L2.6` and `L2.7` directly, even though `L4B` also consumes them. This is likely to preserve high-resolution structural/metric data that might be compressed in the `L4B` cross-sectional panel.
