# Canonical Documentation
Version: docs_v2.1
Generated: 2026-03-08

Sources:
- context/ARTIFACT_FLOW_MAP.md
- context/SYSTEM_MAP.md

# 03. PIPELINE ARCHITECTURE

The research pipeline is structured as a Directed Acyclic Graph (DAG) of processing layers. Each layer is isolated and interacts only through persistent artifacts.

## Execution Model

The pipeline is governed by a central orchestrator (`src_v2/run_pipeline_governed.py`) that enforces:
1. **L0-G Validation**: Pre-execution environment and registry checks.
2. **Sequential Traversal**: Layers are executed in strict dependency order.
3. **Audit Hard-Stop**: If any layer fails validation or determinism checks, the pipeline halts immediately.

## Processing Layers

### Layer 1: Ingestion
- **Logic**: `src_v2/layer1/ingest_binance.py`
- **Purpose**: Deterministic OHLCV capture.
- **Authority**: RAW_INGESTION_L1 Contract.

### Layer 2: Analysis (Relative Strength)
- **Logic**: `src_v2/layer2/pipeline.py`
- **Purpose**: RS curve generation relative to BTC (or other benchmark).
- **Authority**: RS_OUTPUT_L2 Contract.

### Layer 2.6: Structural State
- **Purpose**: Identification of trend/swing structures.
- **Authority**: STRUCTURAL_STATE_L2_6 Contract.

### Layer 2.7: Metric Aggregation
- **Purpose**: Technical scoring (Quality, Strength, etc.).
- **Authority**: METRIC_OUTPUT_L2_7 Contract.

### Layer 4B: CTLE (Cross-Time-Layer-Evaluation)
- **Purpose**: Normalizing scores across the universe over time.
- **Authority**: CTLE_L4B Contract.

### Layer 5: Final Ranking
- **Purpose**: Generation of the canonical cross-sectional leaderboard.
- **Authority**: FINAL_RANKING_L5 Contract.

## Dependency Graph

```mermaid
graph TD
    L1[Layer 1: Raw OHLCV] --> L2[Layer 2: RS Curves]
    L2 --> L2.6[Layer 2.6: Structural]
    L2 --> L2.7[Layer 2.7: Metrics]
    L2.6 --> L5[Layer 5: Rankings]
    L2.7 --> L5
    L4B[Layer 4B: CTLE] --> L5
```
