# EXECUTION MAP v1.0

## 1. Purpose of Execution Map
This document provides a deterministic mapping of the runtime execution order for the system. It is derived entirely from static code inspection of the orchestrators and system integrity modules. It defines the authoritative entry point, governance validation steps, sequential pipeline execution logic, generated artifacts, and post-execution integrity checks.

## 2. Repository Execution Entrypoint

**Path**: `src_v2/run_pipeline_governed.py`
**Module**: `src_v2.layer0_g.orchestrator_guard`
**Function Invoked**: `execute()`

This is the primary script used to initiate a full governed pipeline run. It requires no explicit arguments, relying entirely on the environment configurations and the active `governance/governance_registry.json`.

## 3. Pre-Execution Governance Controls

Before any data is acquired or transformed, the system executes three critical validation gates as dictated by `orchestrator_guard.py`:

1.  **Registry Integrity Validation**
    *   **Module**: `src_v2/layer0_g/registry_validator.py`
    *   **Function**: `validate(registry_path)`
    *   **Purpose**: Ensures `governance/governance_registry.json` is structurally valid and untampered.
2.  **Environment Validation**
    *   **Module**: `src_v2/layer0_g/environment_validator.py`
    *   **Function**: `validate(expected_env_hash, fingerprint_path)`
    *   **Purpose**: Computes and validates `data/governance/environment_fingerprint.json` against the expected hash in the registry.
3.  **Governance Drift Monitor**
    *   **Module**: `src_v2/layer0_g/drift_monitor.py`
    *   **Function**: `check_governance_drift()`
    *   **Purpose**: Evaluates approval states and ensures there is no unapproved active governance drift before the system is allowed to process data.

## 4. Pipeline Stage Definitions & 5. Artifact Production

The pipeline stages correspond identically to those defined in `governance/governance_registry.json` mapped dynamically by `orchestrator_guard.py`.

### LAYER 1
*   **Script Path**: `src_v2/layer1/ingest_binance.py`
*   **Primary Function**: `main()`
*   **Inputs**: Universe (`data/governance/universe_snapshot.json`), Freeze Configuration (`DATA_WINDOW_v2.0.json`), external Binance API klines.
*   **Outputs**: `data/raw_production/{symbol}.json` & `data/raw_production/{symbol}.meta.json`
*   **Downstream Consumers**: Layer 2, Layer 2.6, Layer 2.7, Layer 4B

### LAYER 2
*   **Script Path**: `src_v2/layer2/orchestrator_entry.py`
*   **Primary Function**: `main()`
*   **Inputs**: `data/raw_production/{symbol}.json` (and `BTCUSDT.json` for base relative calculations).
*   **Outputs**: `data/derived/layer2/rs_output__{[sha256]}.json` & `rs_output__{[sha256]}.meta.json` 
*   **Downstream Consumers**: Layer 4B

### LAYER 2_6
*   **Script Path**: `src_v2/layer2_6/orchestrator_entry.py`
*   **Primary Function**: `main()`
*   **Inputs**: `data/raw_production/{symbol}.json`.
*   **Outputs**: `data/derived/layer2_6/structural_state__{sha256}.json` 
*   **Downstream Consumers**: Layer 2.7, Layer 4B, Layer 5

### LAYER 2_7
*   **Script Path**: `src_v2/layer2_7/orchestrator_entry.py`
*   **Primary Function**: `main()`
*   **Inputs**: `data/raw_production/{symbol}.json` (and `BTCUSDT.json`), `data/derived/layer2_6/structural_state__{sha256}.json`.
*   **Outputs**: `data/derived/layer2_7/metric_output__{sha256}.json`
*   **Downstream Consumers**: Layer 4B, Layer 5

### LAYER 4B
*   **Script Path**: `src_v2/layer4b/orchestrator_entry.py`
*   **Primary Function**: `main()`
*   **Inputs**: Raw Files, all L2, L2.6, and L2.7 artifacts, configuration weights (`data/governance/l4b_weights.json`).
*   **Outputs**: `data/derived/layer5_ctle/results__{sha256}.parquet` & `results__{sha256}.meta.json`
*   **Downstream Consumers**: Layer 5

### LAYER 5
*   **Script Path**: `src_v2/layer5/run_layer5_production.py`
*   **Primary Function**: `run_production()` (Note: NOT `main()`)
*   **Inputs**: Filtered states (L2.6), Metrics (L2.7), Panel Rankings (L4B CTLE parquet frames), configuration weights (`data/governance/l5_weights.json`).
*   **Outputs**: `data/derived/layer5/final_ranking__{sha256}.parquet` & `final_ranking__{sha256}.meta.json`

## 6. Post-Execution Integrity Checks

After all configured pipeline sequence scripts finish executing, `orchestrator_guard.py` automatically initiates:

1.  **Generate Post-Execution SIAP Snapshot**
    *   **Module**: `src_v2/system_integrity/generate_siap_snapshot.py`
    *   **Invocation**: Automatically triggered.
    *   **Purpose**: Creates a frozen system state definition mapping code identity, environment, and generated data artifacts for compliance and replay benchmarking.
2.  **Replay Validator**
    *   **Module**: `src_v2/system_integrity/replay_validator.py`
    *   **Invocation**: Automatically triggered using the newly generated `--snapshot` argument.
    *   **Purpose**: Runs an isolated in-memory replay of execution logic to guarantee the emitted Layer 4B and Layer 5 parquet artifacts are fully deterministically reproducible.

*Note: The comprehensive execution audit report generator (`contracts/audit/audit_runtime.py`) exists within the codebase but is NOT automatically invoked by the orchestrator loop.*

## 7. Runtime Execution Order Diagram

```mermaid
graph TD;
    Entry[run_pipeline_governed.py] --> Guard[orchestrator_guard.execute];
    Guard --> RegVal[Registry Validation];
    RegVal --> EnvVal[Environment Validation];
    EnvVal --> DriftMon[Governance Drift Verification];
    
    DriftMon --> L1(src_v2/layer1/ingest_binance.py);
    L1 --> L2(src_v2/layer2/orchestrator_entry.py);
    L2 --> L26(src_v2/layer2_6/orchestrator_entry.py);
    L26 --> L27(src_v2/layer2_7/orchestrator_entry.py);
    L27 --> L4B(src_v2/layer4b/orchestrator_entry.py);
    L4B --> L5(src_v2/layer5/run_layer5_production.py);

    L5 --> Snapshot[generate_siap_snapshot.py];
    Snapshot --> ReplayVal[replay_validator.py];
```

## 8. Notes on Execution Dependencies

- The orchestrator dynamically builds the pipeline sequence by resolving the `stage_registry` defined in the internal configuration.
- Concurrency logic inside individual stages enforces deterministic boundaries like `OMP_NUM_THREADS=1`.
- The system enforces a strict artifact structure; all layers operate predominantly through `data/raw_production` and `data/derived` utilizing highly deterministic file SHA-hash prefixing.
