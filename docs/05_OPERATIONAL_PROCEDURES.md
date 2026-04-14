# Canonical Documentation
Version: docs_v2.1
Generated: 2026-03-08

Sources:
- docs/governance/GOVERNANCE_ACTIVATION_SEQUENCE.md

# 05. OPERATIONAL PROCEDURES

This runbook defines the deterministic sequence for validating and executing the production pipeline.

## Execution Guard

All pipeline operations must be initiated via the Governance Gate:
```powershell
python src_v2/layer0_g/orchestrator_guard.py
```
This script validates the environment, code identity, registry integrity, and freeze window before permitting execution.

## Standard Activation Sequence

1. **Regeneration (Layer 1)**:
   ```powershell
   python src_v2/layer1/ingest_binance.py
   ```
   *Action*: Re-ingests raw data while enforcing freeze boundary and symbol completeness.

2. **Integrity Check (SIAP)**:
   ```powershell
   python src_v2/system_integrity/generate_siap_snapshot.py
   python src_v2/system_integrity/replay_validator.py --snapshot {PATH_TO_SNAPSHOT}
   ```
   *Action*: Attests to the system state and verifies reproducibility against the registry.

3. **Governed Run**:
   ```powershell
   python src_v2/run_pipeline_governed.py
   ```
   *Action*: Executes the full processing DAG (L1 → L2 → L2.6 → L2.7 → L4B → L5) under audit control.

4. **Final Verification**:
   ```powershell
   # Standard validation script
   python src_v2/verify_l5_artifacts.py
   ```

## Incident Response

If an invariant is breached (e.g., non-determinism, freeze violation):
- **Immediate Halt**: Abandon the current run.
- **Incident Log**: Locate `governance_incident__{sha}.json`.
- **Root Cause**: Consult [07_DRIFT_REPORT.md](file:///f:/RelativeStrengthResearch/docs_v2/07_DRIFT_REPORT.md) for known implementation discrepancies.
- **Resolution**: Requires a version-tracked fix or a formal governance exception.
- **Retry**: Only after `L0-G` validation passes on the fixed state.
