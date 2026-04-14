# Pipeline Execution Map
Version: docs_v2.1
Generated: 2026-03-08

Sources:
- src_v2/run_pipeline_governed.py
- src_v2/layer0_g/orchestrator_guard.py
- governance/governance_registry.json

## 1. Pipeline Entrypoint

The primary entrypoint for the governed research pipeline is:
**`src_v2/run_pipeline_governed.py`**

This script invokes the **L0-G Orchestrator Guard** (`src_v2/layer0_g/orchestrator_guard.py`), which validates the system state before sequentially executing the processing layers.

## 2. Layer Execution Flow

The execution sequence is driven by the `stage_registry` in the governance registry.

| Step | Layer Name | Primary Script | Core Logic |
| :--- | :--- | :--- | :--- |
| 1 | **L0-G** | `layer0_g/orchestrator_guard.py` | Environment & Registry Validation |
| 2 | **LAYER1** | `layer1/ingest_binance.py` | Deterministic OHLCV Ingestion |
| 3 | **LAYER2** | `layer2/orchestrator_entry.py` | RS Curve computation (`pipeline.py`) |
| 4 | **LAYER2_6** | `layer2_6/orchestrator_entry.py` | Structural State identification |
| 5 | **LAYER2_7** | `layer2_7/orchestrator_entry.py` | Quality score computation |
| 6 | **LAYER4B** | `layer4b/orchestrator_entry.py` | CTLE Panel building & Normalization |
| 7 | **LAYER5** | `layer5/run_layer5_production.py` | Final Composite Ranking aggregation |

## 3. Artifact Production Map

| Layer | Reads From | Writes To | naming Pattern | Format |
| :--- | :--- | :--- | :--- | :--- |
| **LAYER1** | Binance API | `data/raw_production/` | `{symbol}.json` | JSON |
| **LAYER2** | `raw_production` | `data/derived/layer2/` | `rs_output__{hash}.json` | JSON |
| **LAYER2_6** | `raw_production` | `data/derived/layer2_6/` | `structural_state__{hash}.json` | JSON |
| **LAYER2_7** | `raw_production`, `layer2_6` | `data/derived/layer2_7/` | `metric_output__{hash}.json` | JSON |
| **LAYER4B** | `raw_production`, `layer2`, `layer2_6`, `layer2_7` | `data/derived/layer5_ctle/` | `results__{hash}.parquet` | Parquet |
| **LAYER5** | `layer2_6`, `layer2_7`, `layer5_ctle` | `data/derived/layer5/` | `final_ranking__{hash}.parquet` | Parquet |

## 4. Latest Active Artifacts (Governance State)

The following artifacts represent the current verified production state as defined in `governance/governance_registry.json` and Snapshot `93607bb9...`.

| Layer | Active Artifact |
| :--- | :--- |
| **LAYER4B** | `results__62cd0f0fb3306448196722c8360abbff81f9894263d7bf6fc2ee7d6f012958b4.parquet` |
| **LAYER5** | `final_ranking__0f32ba4d001ed6cfcd5e543cd6a9d3bdebbf8df9cec53b33aa893f60583020c8.parquet` |

## 4. Verified Dependency Graph (Code Derived)

> [!NOTE]
> This graph represents the real dependency structure as verified via static code analysis of the `src_v2` orchestrators and core logic.
> Source: [dependency_analysis.md](file:///f:/RelativeStrengthResearch/docs_v2/dependency_analysis.md)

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

## 5. Script Execution Graph

This graph shows the interaction between the primary entrypoints and the processing stages.

```mermaid
graph TD
    Entry[run_pipeline_governed.py] --> L0G[layer0_g/orchestrator_guard.py]
    L0G --> L1[layer1/ingest_binance.py]
    L0G --> L2[layer2/orchestrator_entry.py]
    L0G --> L2.6[layer2_6/orchestrator_entry.py]
    L0G --> L2.7[layer2_7/orchestrator_entry.py]
    L0G --> L4B[layer4b/orchestrator_entry.py]
    L0G --> L5[layer5/run_layer5_production.py]
    
    L0G --> SIAP[system_integrity/generate_siap_snapshot.py]
    SIAP --> Replay[system_integrity/replay_validator.py]
    Replay --> L0G
    L0G --> State[system_integrity/generate_pipeline_state.py]
```

## 6. Post-Execution State Monitoring

The **Layer State Timeline** (`governance/pipeline_state/`) provides a machine-readable record of the research system's state after every successful governed run. 

### Artifact Reference Strategy

To maintain determinism and observability, the timeline follows a dual-referencing strategy:

#### Rule A — Multi-Artifact Layers (L1, L2, L2.6, L2.7)
Layers producing many artifacts (e.g., one per symbol) record:
- `artifact_count`: Total number of valid artifacts produced (`.json` or `.parquet`).
- `artifact_sample`: A deterministic example artifact (`min(sorted(filenames))`).

#### Rule B — Single-Artifact Layers (L4B, L5)
Layers producing one canonical artifact record:
- `artifact_file`: The exact primary artifact filename (e.g., `final_ranking__<hash>.parquet`).

### Example Snapshot Schema

```json
{
  "timeline_schema_version": "1.0",
  "run_id": "2026-03-08T10:05",
  "timestamp_utc": "2026-03-08T10:05:00Z",
  "pipeline_layer_order": ["LAYER1", "LAYER2", "LAYER2_6", "LAYER2_7", "LAYER4B", "LAYER5"],
  "system_hash": "...",
  "layers": {
    "LAYER1": {
      "artifact_count": 468,
      "artifact_sample": "1INCHUSDT.json",
      "symbol_count": 468,
      "row_count": 1200000,
      "layer_hash": "..."
    },
    "LAYER5": {
      "artifact_file": "final_ranking__<hash>.parquet",
      "symbol_count": 234,
      "row_count": 5000,
      "leaders": [
        {"symbol": "SOL", "rank": 99.3}
      ],
      "layer_hash": "..."
    }
  }
}
```

**Field Explanation**:
- `timeline_schema_version`: Versioning for snapshot structure compatibility.
- `pipeline_layer_order`: Explicit list of layers in their execution sequence.
- `artifact_file`: Exact filename enabling direct traceability to artifact storage.
- `artifact_sample`: Deterministic example for multi-artifact layers.
- `layer_hash`: Aggregate hash of the layer's state (deterministic and SIAP-compatible).

## 6. Orphaned Modules

The following scripts inside `src_v2` are not currently invoked by the primary pipeline entrypoint or its direct dependencies:

- **`layer1/orchestrator_entry.py`**: Legacy L1 orchestrator; superseded by `ingest_binance.py`.
- **`layer1/verify_l1_artifacts.py`**: Standalone verification utility.
- **`layer5/run_layer5.py`**: Local/Development version of the L5 runner.
- **`system_integrity/activate_governance.py`**: One-time governance activation utility.
- **`system_integrity/verify_system_integrity.py`**: Standalone system-wide verification script.
