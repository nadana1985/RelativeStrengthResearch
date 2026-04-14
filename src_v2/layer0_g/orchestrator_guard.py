import os
import sys
import json
import subprocess
import datetime
from pathlib import Path
from src_v2.layer0_g import registry_validator
from src_v2.layer0_g import environment_validator
from src_v2.layer0_g import drift_monitor
from src_v2.layer0_g import halt_protocol
from src_v2.layer0_g.exceptions import GovernanceViolation

def _promote_snapshot(snapshot_path: str, registry_path: str):
    """
    Promotes the given snapshot to the active governance state in the registry.
    """
    print(f"[INFO] promoting snapshot: {snapshot_path}")
    
    # 1. Load Snapshot
    with open(snapshot_path, "r", encoding="utf-8") as f:
        snapshot = json.load(f)
    
    system_hash = snapshot.get("system_hash")
    artifact_hash_map = snapshot.get("artifact_hash_map", {})
    
    if not system_hash:
        raise GovernanceViolation("Snapshot missing 'system_hash'.")
        
    # 2. Validate Snapshot Completeness
    # Support both legacy and V2 keys for promotion criteria
    l5_hash = artifact_hash_map.get("FINAL_L5_V2") or artifact_hash_map.get("LAYER5")
    if not l5_hash:
        print("[WARN] snapshot missing FINAL_L5_V2 / LAYER5 artifacts. Aborting promotion.")
        return
        
    # 3. Load Registry
    with open(registry_path, "r", encoding="utf-8") as f:
        registry = json.load(f)
        
    # 4. Update Governance State
    # Note: Using datetime.timezone.utc for Python 3.11+ compatibility
    now_utc = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    
    registry["governance_state"] = {
        "state": "ACTIVE",
        "activation_timestamp_utc": now_utc,
        "activation_system_hash": system_hash,
        "activation_snapshot": snapshot_path
    }
    
    # 5. Update Snapshot Registry
    siap_registry = registry.get("siap_snapshot_registry", [])
    if system_hash not in siap_registry:
        siap_registry.append(system_hash)
    registry["siap_snapshot_registry"] = siap_registry
    
    # 6. Recompute Registry Hash
    registry["registry_hash"] = registry_validator.compute_registry_hash(registry)
    
    # 7. Save Registry (Atomic-like write)
    tmp_path = f"{registry_path}.tmp"
    with open(tmp_path, "w", encoding="utf-8") as f:
        json.dump(registry, f, indent=4, sort_keys=True)
    
    os.replace(tmp_path, registry_path)
    print(f"[INFO] snapshot promoted successfully. Registry updated with hash: {registry['registry_hash']}")

def validate_governance_state():
    print("[INFO] Executing L0-G Pre-Execution Validation Layer...")
    registry_path = "governance/governance_registry.json"
    root_dir = os.getcwd()
    
    if not os.path.exists(registry_path):
        raise RuntimeError("Governance violation: governance_registry.json is missing.")
        
    try:
        with open(registry_path, "r", encoding="utf-8") as f:
            registry = json.load(f)
    except json.JSONDecodeError:
        raise RuntimeError("Governance violation: governance_registry.json is malformed.")
        
    required_keys = ["artifact_hash_map", "governance_state", "stage_registry"]
    for k in required_keys:
        if k not in registry:
            raise RuntimeError(f"Governance violation: registry missing key '{k}'.")
            
    snapshot_path = registry["governance_state"].get("activation_snapshot")
    if not snapshot_path or not os.path.exists(snapshot_path):
        raise RuntimeError(f"Governance violation: activation_snapshot '{snapshot_path}' is missing.")
        
    try:
        with open(snapshot_path, "r", encoding="utf-8") as f:
            snapshot = json.load(f)
    except json.JSONDecodeError:
        raise RuntimeError("Governance violation: activation_snapshot is malformed.")
        
    if "artifact_hash_map" not in snapshot:
        raise RuntimeError("Governance violation: snapshot missing 'artifact_hash_map' at root. Strict structure required.")
        
    reg_map = registry["artifact_hash_map"]
    snap_map = snapshot["artifact_hash_map"]
    
    # 3. Enforce Full Hash Map Equality (Keys + Values explicitly identical)
    if reg_map != snap_map:
        raise RuntimeError("Governance violation: Registry and snapshot artifact_hash_map do not match exactly (keys and values).")
        
    # 5. Verify Schema Version consistency
    l4b_stage = registry["stage_registry"].get("LAYER4B", {})
    if l4b_stage.get("contract_version") not in ["v2.1", "L4B_SCHEMA_v2.0"]:
        raise RuntimeError("Governance violation: LAYER4B contract_version mismatch.")
        
    l5_stage = registry["stage_registry"].get("LAYER5", {})
    if l5_stage.get("contract_version") not in ["L5_SCHEMA_v2.0"]:
        raise RuntimeError("Governance violation: LAYER5 contract_version mismatch.")
        
    # 4. Verify Artifact Existence and Uniqueness
    for layer, expected_hash in reg_map.items():
        if expected_hash == "MISSING":
            continue
            
        stage_info = registry["stage_registry"].get(layer)
        if not stage_info:
            continue
            
        rel_path = stage_info.get("artifact_path")
        if not rel_path:
            continue
            
        dir_path = os.path.join(root_dir, rel_path)
        if not os.path.exists(dir_path):
            raise RuntimeError(f"Governance violation: Artifact directory {dir_path} missing for {layer}.")
            
        prefix = ""
        ext = ""
        if layer in ["LAYER4B", "CTLE_L4B_V2"]:
            prefix = "results__"
            ext = ".parquet"
            layer_type = "L4B"
        elif layer in ["LAYER5", "FINAL_L5_V2"]:
            prefix = "final_ranking__"
            ext = ".parquet"
            layer_type = "L5"
        else:
            continue
            
        expected_filename = f"{prefix}{expected_hash}{ext}"
        
        # Uniqueness guard: Enforce exactly one match in directory
        all_files = os.listdir(dir_path)
        
        if expected_filename not in all_files:
            raise RuntimeError(f"Governance violation: Missing expected artifact {expected_filename} in {dir_path}.")
            
        if sum(1 for f in all_files if f == expected_filename) != 1:
            raise RuntimeError(f"Governance violation: Duplicate artifact names found for {expected_filename} in {dir_path}.")
            
        ambiguous_files = [f for f in all_files if f.startswith(prefix) and f.endswith(ext) and f != expected_filename]
        if ambiguous_files:
            raise RuntimeError(f"Governance violation: Ambiguous artifacts found overlapping expected namespace: {ambiguous_files}")
            
        expected_filepath = os.path.join(dir_path, expected_filename)
        if layer_type == "L4B":
            import pandas as pd
            from src_v2.layer4b.artifact import compute_artifact_sha256
            df = pd.read_parquet(expected_filepath)
            
            if len(df) == 0:
                raise RuntimeError("Governance violation: L4B artifact contains zero rows")
                
            # Enforce exact schema and deterministic ordering
            required_cols = ["date", "symbol", "delta_t", "regime_phase", "event_timestamp", "event_age"]
            if list(df.columns) != required_cols:
                raise RuntimeError("Governance violation: L4B schema mismatch before hashing")
            df = df.sort_values(["date", "symbol"]).reset_index(drop=True)
            
            computed_hash = compute_artifact_sha256(df)
        elif layer_type == "L5":
            import hashlib
            h = hashlib.sha256()
            with open(expected_filepath, "rb") as f:
                while chunk := f.read(8192):
                    h.update(chunk)
            computed_hash = h.hexdigest()
        else:
            raise RuntimeError(f"Governance violation: Unknown layer type for '{layer}' in hash verification")
            
        if computed_hash != expected_hash:
            raise RuntimeError(f"Governance violation: Artifact content hash mismatch for {expected_filename}. Expected {expected_hash}, got {computed_hash}.")
            
    print("[INFO] L0-G Pre-Execution Validation Passed.")
    return True

def execute(execution_manifest=None):
    """
    Top-level governance gate for pipeline execution.
    """
    root_dir = Path(os.getcwd())
    registry_path = "governance/governance_registry.json"
    fingerprint_path = "data/governance/environment_fingerprint.json"
    
    registry = None
    current_stage = "STARTUP"
    
    try:
        # 1. Registry Integrity
        registry = registry_validator.validate(registry_path)
        print("[INFO] registry validated")
        
        # 2. Environment Validation
        expected_env_hash = registry.get("environment_hash")
        environment_validator.validate(expected_env_hash, fingerprint_path)
        print("[INFO] environment validated")
        
        # 3. Governance Drift Monitor
        drift_monitor.check_governance_drift()
        
        # 4. Load Execution Registry
        execution_registry = registry.get("execution_registry")
        artifact_hash_map = registry.get("artifact_hash_map", {})
        
        stages_to_run = registry.get("stage_registry", {})
        
        for stage_name, meta in stages_to_run.items():
            current_stage = stage_name
            script_path = meta.get("script")
            expected_hash = artifact_hash_map.get(stage_name)
            
            if not script_path:
                raise GovernanceViolation(f"Stage {stage_name} missing script path in registry.")
                
            print(f"[INFO] executing stage {stage_name}")
            
            # Execute step with PYTHONPATH to ensure module resolution
            env = os.environ.copy()
            env["PYTHONPATH"] = str(root_dir)
            
            # Enforce determinism thread limits
            env["OMP_NUM_THREADS"] = "1"
            env["MKL_NUM_THREADS"] = "1"
            env["OPENBLAS_NUM_THREADS"] = "1"
            env["NUMEXPR_NUM_THREADS"] = "1"
            
            # Build command
            cmd = [sys.executable, script_path]
            
            # Inject Execution Manifest ONLY into LAYER1
            if stage_name == "LAYER1" and execution_manifest:
                print(f"[INFO] Injecting manifest into {stage_name}: {execution_manifest}")
                cmd.extend(["--execution-manifest", execution_manifest])
            
            result = subprocess.run(cmd, capture_output=False, env=env)
            if result.returncode != 0:
                raise GovernanceViolation(f"Stage {stage_name} failed with return code {result.returncode}")
                
            print(f"[INFO] stage {stage_name} completed")
            
            # Verify artifact (if expected hash is provided)
            # Find the artifact path from meta or standard locations
            # We assume the artifact path is defined in the stage metadata or known by convention.
            # For Phase 4, we use the registry's artifact_hash_map.
            
            artifact_path = meta.get("artifact_path")
            if artifact_path and expected_hash:
                drift_monitor.verify_artifact(stage_name, artifact_path, expected_hash)
                print(f"[INFO] artifact hash verified")

        print("[INFO] pipeline execution completed")

        # 5. Post-Execution SIAP Snapshot
        print("[INFO] generating SIAP snapshot")
        siap_result = subprocess.run(
            [sys.executable, "src_v2/system_integrity/generate_siap_snapshot.py"],
            capture_output=True,
            text=True,
            check=True
        )
        sys.stdout.write(siap_result.stdout)
        if hasattr(siap_result, "stderr") and siap_result.stderr:
            sys.stderr.write(siap_result.stderr)
            
        snapshot_path = None
        for line in siap_result.stdout.splitlines():
            if line.startswith("SIAP Snapshot created:"):
                # Split on the exact prefix
                snapshot_path = line.split("SIAP Snapshot created:")[1].strip()
                break
                
        if not snapshot_path:
            raise GovernanceViolation("Failed to parse SIAP snapshot path from generator output.")

        # 6. Replay Validation
        print(f"[INFO] running replay validator with snapshot: {snapshot_path}")
        subprocess.run(
            [sys.executable, "src_v2/system_integrity/replay_validator.py", "--snapshot", snapshot_path],
            check=True
        )

        # 7. Automatic Snapshot Promotion
        _promote_snapshot(snapshot_path, registry_path)

        # 8. Post-Promotion Layer State Timeline
        print("[INFO] generating Layer State Timeline")
        subprocess.run(
            [sys.executable, "src_v2/system_integrity/generate_pipeline_state.py"],
            check=False  # Do not halt pipeline if timeline generation fails
        )

    except GovernanceViolation as gv:
        reg_hash = registry.get("registry_hash", "UNKNOWN") if registry else "UNKNOWN"
        env_hash = registry.get("environment_hash", "UNKNOWN") if registry else "UNKNOWN"
        halt_protocol.emit_incident_and_halt(
            reason=str(gv),
            stage=current_stage,
            registry_hash=reg_hash,
            environment_hash=env_hash,
            artifact_hashes=registry.get("artifact_hash_map") if registry else {}
        )
    except Exception as e:
        reg_hash = registry.get("registry_hash", "UNKNOWN") if registry else "UNKNOWN"
        halt_protocol.emit_incident_and_halt(
            reason=f"Unexpected error: {str(e)}",
            stage=current_stage,
            registry_hash=reg_hash
        )

def validate_only():
    """
    Runs only the governance gate validations without executing the pipeline.
    """
    root_dir = Path(os.getcwd())
    registry_path = "governance/governance_registry.json"
    fingerprint_path = "data/governance/environment_fingerprint.json"
    
    # 1. Registry Integrity
    registry = registry_validator.validate(registry_path)
    
    # 2. Environment Validation
    expected_env_hash = registry.get("environment_hash")
    environment_validator.validate(expected_env_hash, fingerprint_path)
    
    # 3. Governance Drift Monitor
    drift_monitor.check_governance_drift()
    
    print("GOVERNANCE STATE: VALID")

if __name__ == "__main__":
    try:
        validate_only()
    except GovernanceViolation as gv:
        print(f"GOVERNANCE STATE: INVALID - {str(gv)}")
        sys.exit(1)
    except Exception as e:
        print(f"GOVERNANCE STATE: INVALID - Unexpected error: {str(e)}")
        sys.exit(1)

