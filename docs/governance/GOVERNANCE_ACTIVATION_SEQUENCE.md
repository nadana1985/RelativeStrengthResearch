# GOVERNANCE ACTIVATION SEQUENCE: POST-L1-FREEZE-FIX

This execution playbook defines the deterministic sequence to reactivate the governance-controlled pipeline after resolving the Layer-1 ingestion freeze defect. The system must halt immediately if any invariant fails during this procedure.

---

## **STEP 0 — Governance Gate Validation**

**1. Exact command sequence**
```powershell
python src_v2/layer0_g/orchestrator_guard.py
```

**2. Verification logic**
- Validates execution registry integrity.
- Validates environment fingerprint.
- Validates governance state legitimacy.
- Validates freeze authority before pipeline execution.

**3. Failure conditions**
- Registry hash mismatch, unauthorized environment, or invalid governance state.

**4. Expected artifacts per step**
- Terminal output confirming `GOVERNANCE STATE: VALID` (or equivalent success log).

**5. Halt conditions**
- Pipeline execution is blocked if L0-G guard fails any validation check.

---

## **STEP 1 — Regenerate Layer-1 Artifacts**

**1. Exact command sequence**
```powershell
python src_v2/layer1/ingest_binance.py
```

**2. Verification logic**
- Verify candle timestamps are strictly ascending for every symbol.
- Extract the prefix (all records where `ts <= freeze_timestamp`) and verify it against the old L1 prefix state (no records deleted or modified).
- **Universe Completeness Validation**:
  ```python
  import json
  import glob
  import os

  expected_symbols = json.load(open("data/governance/universe_snapshot.json"))["symbols"]
  produced_files = glob.glob("data/raw_production/*.json")
  # Filter out sidecars
  produced_files = [f for f in produced_files if not f.endswith(".meta.json")]

  if len(produced_files) != len(expected_symbols):
      raise RuntimeError(f"Universe invariant failed! Expected {len(expected_symbols)} artifacts, but generated {len(produced_files)}.")
  ```

**3. Failure conditions**
- Binance API rate limits blocking completion, resulting in incomplete symbol coverage.
- Records out-of-order or duplicate timestamps detected.
- Any network, timeout, or parsing error that stops the ingestion mid-way.
- **Symbol Completeness Violation**: the number of written JSON files does not match the total symbol count inside `data/governance/universe_snapshot.json`.

**4. Expected artifacts per step**
- `data/raw_production/{SYMBOL}.json`
- `data/raw_production/{SYMBOL}.meta.json`

**5. Halt conditions**
- If the ingestion script fails for any symbol, if validation detects a discrepancy in timestamp sorting, or if the actual number of generated artifacts does not perfectly match the governance universe size.

---

## **STEP 1B — Layer-1 Determinism Check**

**1. Exact command sequence**
Run ingestion twice and compare the resulting artifact hashes:
```powershell
# Run 1
python src_v2/layer1/ingest_binance.py
Get-FileHash data/raw_production/*.json > hash_run1.txt

# Run 2
python src_v2/layer1/ingest_binance.py
Get-FileHash data/raw_production/*.json > hash_run2.txt

# Compare
Compare-Object -ReferenceObject (Get-Content hash_run1.txt) -DifferenceObject (Get-Content hash_run2.txt)
```

**2. Verification logic**
- Compare SHA256 hashes of all L1 artifacts between two consecutive runs.

**3. Failure conditions**
- Any difference found between the two sets of hashes.

**4. Expected artifacts per step**
- None (temporary hash files can be discarded).

**5. Halt conditions**
- If non-determinism is detected in L1 ingestion, HALT immediately. Hidden nondeterminism violates the constitutional invariant.

---

## **STEP 2 — Validate Freeze Prefix Immutability**

**1. Exact command sequence**
Execute the following verification script logic:
```python
import json, hashlib, glob, os

# 1. Load freeze_timestamp_ms
with open("data/governance/DATA_WINDOW_v2.0.json") as f:
    freeze_ts = json.load(f)["freeze_timestamp_ms"]

# Get Latest SIAP Snapshot from Governance Registry
with open("governance/governance_registry.json") as f:
    registry = json.load(f)

# Assuming the registry keys the active snapshot
active_snapshot_path = registry.get("system_integrity_snapshot")
assert os.path.exists(active_snapshot_path), f"SIAP snapshot missing at {active_snapshot_path}"

with open(active_snapshot_path) as f:
    siap_data = json.load(f)

# The snapshot typically stores a combined hash or individual hashes
expected_prefix_sha = siap_data.get("freeze_prefix_sha")

# 2. Extract Prefix & 3. Compute SHA256
for filepath in glob.glob("data/raw_production/*.json"):
    with open(filepath) as f:
        records = json.load(f)
    prefix_records = [r for r in records if r["ts"] <= freeze_ts]
    
    # Assert prefix is chronologically sorted
    timestamps = [r["ts"] for r in prefix_records]
    assert timestamps == sorted(timestamps), f"Chronological drift in prefix for {filepath}"
    
    canonical = json.dumps(prefix_records, sort_keys=True, separators=(',', ':'))
    prefix_hash = hashlib.sha256(canonical.encode('utf-8')).hexdigest()
    
    # 4. Compare against stored historical prefix hash
    # Example logic using the SIAP artifact map
    symbol = os.path.splitext(os.path.basename(filepath))[0]
    expected_hash_for_symbol = siap_data.get("artifact_hash_map", {}).get("LAYER1", {}).get(symbol, expected_prefix_sha)
    
    if prefix_hash != expected_hash_for_symbol:
        raise RuntimeError(f"Freeze prefix violation in {filepath}! Expected {expected_hash_for_symbol}, got {prefix_hash}")
    else:
        print(f"{symbol}: prefix validation PASSED")
```

**2. Verification logic**
- Identify all L1 JSON artifacts.
- Filter records to `ts <= freeze_timestamp_ms`.
- Canonicalize to JSON and hash using SHA256.
- Compare computed hash exactly against the frozen historical prefix hash.

**3. Failure conditions**
- Any prefix mutation (data inside the freeze window differs).
- Any record insertion where `ts <= freeze`.
- Any record deletion where `ts <= freeze`.

**4. Expected artifacts per step**
- Verification report of prefix hashes matching the governance master record.

**5. Halt conditions**
- If ANY prefix violation is detected, HALT execution immediately and report the offending symbol.

---

## **STEP 3 — Execute Governance Audit**

**1. Exact command sequence**
```powershell
python contracts/audit/audit_runtime.py
```

**2. Verification logic**
- The audit runs the pipeline twice back-to-back.
- It computes and compares artifact SHA256 hashes generated in both runs.
- **Audit verifies**: determinism, schema compliance, freeze immutability, cross-asset isolation, and error propagation.

**3. Failure conditions**
- Non-deterministic hashes between runs.
- Schema violations (keys missing or extra keys present).
- Changes to one asset contaminating the results of another asset.
- Missing L1 error propagation to downstream layers.

**4. Expected artifacts per step**
- System stdout displaying `ALL RUNTIME CHECKS PASSED. [ACCEPTED]`.
- Regenerated derived artifacts from the audit pipeline passes (overwritten deterministically).

**5. Halt conditions**
- If the audit fails (mismatched hashes or invariant violations detected), HALT execution and report the invariant violation.

---

## **STEP 4 — Generate SIAP System Snapshot**

**1. Exact command sequence**
```powershell
python src_v2/system_integrity/generate_siap_snapshot.py
```

**2. Verification logic**
- Locate the snapshot in exactly `governance/snapshots/siap_snapshot__{system_hash}.json`.
- Verify it is Canonical JSON, sorted alphabetically, and strictly content-addressable.
- Verify presence of `constitution_version`, `governance_state`, `environment_fingerprint`, `execution_registry_hash`, `stage_registry_hash`, `freeze_prefix_sha`, and `artifact_hash_map`.
- `artifact_hash_map` must explicitly include keys: `LAYER1`, `LAYER2`, `LAYER2_6`, `LAYER2_7`, `LAYER4B`, `LAYER5`.

**3. Failure conditions**
- Missing environment fingerprint or git hash preventing snapshot completion.
- One or more layers in the DAG fails to produce a hashable canonical state.

**4. Expected artifacts per step**
- `governance/snapshots/siap_snapshot__{system_hash}.json`

**5. Halt conditions**
- If snapshot serialization fails or required keys cannot be populated.

---

## **STEP 5 — Snapshot Replay Validation**

**1. Exact command sequence**
```powershell
python src_v2/system_integrity/replay_validator.py --snapshot governance/snapshots/siap_snapshot__<hash>.json
```
*(Replace `governance/snapshots/siap_snapshot__<hash>.json` with the exact path generated in Step 4).*

**2. Verification logic**
- Recompute artifact hashes from disk in the current environment.
- Compare with the snapshot hash map strictly.
- Ensure identical artifact SHA256 hashes, identical prefix hashes, and identical registry hashes.

**3. Failure conditions**
- Replay environment produces a divergent hash from the recorded snapshot representation.
- Prefix hash mismatch or failure to load registry hashes.

**4. Expected artifacts per step**
- Replay confirmation log (validation Success).

**5. Halt conditions**
- If ANY hash mismatch is found between the newly computed state and the snapshot, HALT execution and report replay divergence.

---

## **STEP 6 — Activate Governed Production Pipeline**

**1. Exact command sequence**

*Note: The unified execution authority is `src_v2/run_pipeline_governed.py`, which invokes the orchestrator to execute the entire DAG in governed sequence.*
```powershell
python src_v2/run_pipeline_governed.py
```

**2. Verification logic**
- Verify the orchestrator launches and enforces governance authority across all stages.
- Verify sequential success of L1 → L2 → L2.6 → L2.7 → L4B → L5.

**3. Failure conditions**
- Any orchestrator exception or sub-stage failure immediately halts the process.

**4. Expected artifacts per step**
- Pipeline runtime confirmation logs.
- Generation of the ultimate Layer 5 artifact at `data/derived/layer5/final_ranking__*.parquet` (plus all intermediate layer artifacts).

**5. Halt conditions**
- If ANY sequence fails during the run, the pipeline aborts. No partial execution is allowed.

---

## **STEP 7 — Final Artifact Verification**

Validate that the pipeline has definitively completed by confirming the final artifacts:
1. `data/derived/layer5_ctle/results__*.parquet` (L4B CTLE DataFrame)
    `data/derived/layer5_ctle/results__*.parquet`
    `data/derived/layer5_ctle/results__*.meta.json`

2.  Ensure output Parquet files are accessible and pass pandas loading logic.
    ```python
    import pandas as pd
    import glob
    
    # Check L4B CTLE DataFrame
    l4b_files = glob.glob("data/derived/layer5_ctle/results__*.parquet")
    for f in l4b_files:
        df = pd.read_parquet(f)
        assert not df.empty, f"L4B Artifact {f} is empty!"
        print(f"L4B Artifact verified: {f}")
        
    # Check L5 Final Output
    l5_files = glob.glob("data/derived/layer5/final_ranking__*.parquet")
    for f in l5_files:
        df = pd.read_parquet(f)
        assert not df.empty, f"L5 Artifact {f} is empty!"
        print(f"L5 Artifact verified: {f}")
        
    assert len(l4b_files) > 0, "No L4B artifacts found!"
    assert len(l5_files) > 0, "No L5 artifacts found!"
    ```

**3. Failure conditions**
- Terminal L4B or L5 artifacts were not produced or contain zero rows.

**4. Expected artifacts per step**
- Output data frames verified.

**5. Halt conditions**
- If any canonical artifact fails deserialization or is entirely absent at completion.

---

### **ACTIVATION COMPLETE**

Once `STEP 7` is completed with zero failures or divergences, the pipeline environment has successfully enforced:
1. L0-G runtime authority validation
2. Real-time deterministic artifact generation (L1)
3. Cryptographic attestation to frozen historical truth (prefix validation)
4. Rigorous execution determinism (audit test)
5. Upstream state reproducibility (SIAP validation)
6. Downstream state processing (Governed DAG traversal)

The system baseline has been secured and governance is restored.
