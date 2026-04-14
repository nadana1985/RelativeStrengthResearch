# EXECUTION_STATE_MACHINE.md

## 1. PURPOSE

The Execution State Machine describes the deterministic runtime lifecycle of the governed pipeline. This document defines the exact execution states, transition boundaries, halt triggers, and artifact emission sequence as strictly codified and observable within the current repository logic (specifically the `layer0_g` and `system_integrity` modules). 

This is not a theoretical architecture document; it represents the literal operational lifecycle of the execution orchestrator (`orchestrator_guard.py`).

---

## 2. STATE DEFINITIONS

### STATE: `STARTUP`
- **Description:** Initialization gate performing continuous integrity checks and structural validations prior to executing any pipeline workloads.
- **Entry Condition:** Execution of `run_pipeline_governed.py` initializing `orchestrator_guard.execute()`.
- **Exit Condition:** Registry hash verification, environment fingerprint validation, and full governance drift checks pass successfully.
- **Triggered By:** `orchestrator_guard.execute()`
- **Failure Condition:** Validation failure (e.g., hash mismatch), triggering a `GovernanceViolation` and transition to the `HALT` state.

### STATE: `EXECUTION_STAGES`
- **Description:** Iterative, sequential execution of pipeline processing stages dynamically defined within the registry.
- **Entry Condition:** Successful exit from `STARTUP` validating system integrity, or the successful completion of the preceding execution stage.
- **Exit Condition:** The executed subprocess exits with return code `0`, and its generated artifact checksum is fully verified against the structural expectation.
- **Triggered By:** `orchestrator_guard.py` traversing the `stage_registry` mappings.
- **Failure Condition:** Subprocess explicitly returns a non-zero exit code, an expected artifact is not generated, or an artifact hash drifts from expectations.

### STATE: `POST_EXECUTION`
- **Description:** Terminal validation and state materialization. The pipeline computes the total system footprint and validates deterministic historical reproducibility.
- **Entry Condition:** All registered `EXECUTION_STAGES` have completed and verified successfully.
- **Exit Condition:** The SIAP snapshot is generated and the external replay validator processes the snapshot with absolute success.
- **Triggered By:** `orchestrator_guard.py` executing `generate_siap_snapshot.py` followed by `replay_validator.py`.
- **Failure Condition:** Missing metrics during SIAP generation, or reproducibility logic fails to match the artifact baseline (replay hash divergence).

### STATE: `HALT`
- **Description:** Hard terminal stop of the local pipeline due to an integrity incident. All subsequent workloads are abandoned.
- **Entry Condition:** An unhandled pipeline `Exception` or an explicit `GovernanceViolation`.
- **Exit Condition:** None. Execution terminates immediately with exit code `1` (`sys.exit(1)`).
- **Triggered By:** System exceptions routed to `halt_protocol.emit_incident_and_halt`.
- **Failure Condition:** N/A.

---

## 3. STATE TRANSITION RULES

### `STARTUP` → `EXECUTION_STAGES`
- **Trigger:** Environment and Governance Drift verifications compute successful states against registry baselines.
- **Responsible Module:** `src_v2/layer0_g/orchestrator_guard.py` (Lines ~33-46)
- **Code Location:** `orchestrator_guard.py` proceeding to process the `stage_registry` lookup.

### `EXECUTION_STAGES` → `EXECUTION_STAGES` (Loop)
- **Trigger:** A stage script returns `0` and its produced artifact completes hash verification.
- **Responsible Module:** `src_v2/layer0_g/orchestrator_guard.py` (Lines ~68-83)
- **Code Location:** Loop iteration inside `orchestrator_guard.py` processing internal registry boundaries.

### `EXECUTION_STAGES` → `POST_EXECUTION`
- **Trigger:** Completion of the final item in the `stage_registry` sequence.
- **Responsible Module:** `src_v2/layer0_g/orchestrator_guard.py` (Line ~86)
- **Code Location:** Post-loop transition initiating SIAP snapshot generation (`generate_siap_snapshot.py`).

### `POST_EXECUTION` → `TERMINATION` (Completed)
- **Trigger:** Successful validation resolution from `replay_validator.py`.
- **Responsible Module:** `src_v2/layer0_g/orchestrator_guard.py` (Lines ~108-114)
- **Code Location:** Completion of the `subprocess.run` trigger for the replay validator.

### `*` (Any State) → `HALT`
- **Trigger:** Subprocess failure (returns `!= 0`), cryptographic mismatch, snapshot derivation failure, or validation protocol failure.
- **Responsible Module:** `src_v2/layer0_g/halt_protocol.py`
- **Code Location:** `orchestrator_guard.py` global `except GovernanceViolation`/`except Exception` blocks routing to `emit_incident_and_halt`.

---

## 4. HALT CONDITIONS

| Violation Type | Module Triggering Halt | Exit Code | Artifacts Generated |
| --- | --- | --- | --- |
| **Registry Tampering / Mismatch** | `registry_validator.py` | `1` | `governance_incident__<id>.json` (root context) |
| **Environment Key Corruption** | `environment_validator.py` | `1` | `governance_incident__<id>.json` (root context) |
| **Snapshot/Code Identity/Universe Drift** | `drift_monitor.py` | `1` | `governance/incidents/governance_incident__<timestamp>.json`<br>and `governance_incident__<id>.json` (root) |
| **Execution Subprocess Failure** | `orchestrator_guard.py` | `1` | `governance_incident__<id>.json` (root context) |
| **Artifact Checksum Drift** | `orchestrator_guard.py` / `drift_monitor.py` | `1` | `governance_incident__<id>.json` |
| **Replay Reproducibility Failure** | `replay_validator.py` | `1` | `governance/incidents/governance_incident__<timestamp>.json`<br>and `governance_incident__<id>.json` (root) |

---

## 5. ARTIFACT EMISSION BY STATE

| State | Artifact Name | Storage Location | Responsible Module |
| --- | --- | --- | --- |
| **STARTUP** | None | N/A | N/A |
| **EXECUTION_STAGES** | Dynamic Pipeline Output Files | Map context (e.g., `data/derived/layer2/`) | Respective execution script per `stage_registry` |
| **POST_EXECUTION** | `siap_snapshot__<hash>.json` | `governance/snapshots/` | `generate_siap_snapshot.py` |
| **HALT** | `governance_incident__<id>.json` | Roots (`./`) / `governance/incidents/` | `halt_protocol.py`, `drift_monitor.py`, `replay_validator.py` |

---

## 6. GOVERNANCE ENFORCEMENT POINTS

* **Registry Validation:** `src_v2/layer0_g/registry_validator.py` ensures execution mappings remain secure.
* **Environment Validation:** `src_v2/layer0_g/environment_validator.py` restricts platform compatibility logic.
* **Drift Validation (Code, System, Freezes, Artifacts, Snapshots):** `src_v2/layer0_g/drift_monitor.py` identifies divergent structural dependencies prior to execution.
* **Thread / Determinism Constraint:** `src_v2/layer0_g/orchestrator_guard.py` enforces single-threaded environment variables (`OMP_NUM_THREADS="1"`, etc.).
* **Stage Script Artifact Integrity:** `src_v2/layer0_g/orchestrator_guard.py` validates checksum targets for artifacts on stage exit.
* **Snapshot Derivation:** `src_v2/system_integrity/generate_siap_snapshot.py` seals global pipeline logic via deterministic SIAP structures.
* **Replay Reproducibility:** `src_v2/system_integrity/replay_validator.py` hashes replay outputs ensuring baseline replication passes without deviation.
* **Incident Containment:** `src_v2/layer0_g/halt_protocol.py` executes strict exits capturing relevant environmental constraints prior to shutdown.

---

## 7. EXECUTION FLOW DIAGRAM

```mermaid
graph TD
    START((Initiate Pipeline)) --> STARTUP
    
    subgraph STARTUP_PHASE [STARTUP validations]
        STARTUP --> VAL_REG{Validate Registry}
        VAL_REG -- Pass --> VAL_ENV{Validate Environment}
        VAL_ENV -- Pass --> VAL_DRIFT{Drift Monitor}
        VAL_DRIFT -- Pass --> EXECUTION_STAGES
    end

    subgraph EXECUTION_PHASE [EXECUTION_STAGES loop]
        EXECUTION_STAGES --> RUN_STAGE{Execute Next Stage}
        RUN_STAGE -- Verify Hash --> NEXT_STAGE{More stages?}
        NEXT_STAGE -- Yes --> RUN_STAGE
        NEXT_STAGE -- No --> POST_EXECUTION
    end

    subgraph POST_EXECUTION_PHASE [POST_EXECUTION logic]
        POST_EXECUTION --> GEN_SIAP[Generate SIAP Snapshot]
        GEN_SIAP --> RUN_REPLAY[Run Replay Validator]
        RUN_REPLAY -- Success --> END((Pipeline Completed))
    end

    %% Halt Transitions
    VAL_REG -- Fail --> HALT
    VAL_ENV -- Fail --> HALT
    VAL_DRIFT -- Fail --> HALT
    RUN_STAGE -- Fail / Drift --> HALT
    RUN_REPLAY -- Divergence --> HALT
    STARTUP_PHASE -. Exception .-> HALT
    EXECUTION_PHASE -. Exception .-> HALT
    POST_EXECUTION_PHASE -. Exception .-> HALT

    HALT[HALT: Emit Incident & exit 1] --> TERMINATE((Abort))
```

---

## 8. UNKNOWN OR UNRESOLVED STATES

* **Internal Layer Application States:** Detailed algorithmic stages (such as structural mappings, matrix derivations, etc.) are encapsulated purely inside subprocess scripts mapping dynamically to `stage_registry`. Since this cannot be extracted at an orchestrator level automatically it is marked as `UNKNOWN — NOT DERIVABLE FROM CURRENT REPOSITORY`.
* **System Bootstrap Sequence (Activation):** The pipeline has rigid dependency on existing `governance_registry.json` and SIAP baselines. The actual structural operational sequence to originally generate a root blank slate registry or perform a clean *activation state cycle* is not present inside `run_pipeline_governed.py` logic. It is defined outside execution cycles and is therefore marked as `UNKNOWN — NOT DERIVABLE FROM CURRENT REPOSITORY`.
