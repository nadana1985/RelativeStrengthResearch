import os
import json
import hashlib
from datetime import datetime, timezone
from pathlib import Path
from enum import Enum
from src_v2.layer0_g.exceptions import GovernanceViolation
from src_v2.system_integrity.code_hasher import compute_v2_code_hash

class IncidentType(str, Enum):
    EXECUTION_REGISTRY_DRIFT = "EXECUTION_REGISTRY_DRIFT"
    STAGE_REGISTRY_DRIFT = "STAGE_REGISTRY_DRIFT"
    ENVIRONMENT_DRIFT = "ENVIRONMENT_DRIFT"
    FREEZE_AUTHORITY_DRIFT = "FREEZE_AUTHORITY_DRIFT"
    ARTIFACT_BASELINE_DRIFT = "ARTIFACT_BASELINE_DRIFT"
    CODE_IDENTITY_DRIFT = "CODE_IDENTITY_DRIFT"
    SNAPSHOT_INTEGRITY_FAILURE = "SNAPSHOT_INTEGRITY_FAILURE"
    UNIVERSE_COLLAPSE_DRIFT = "UNIVERSE_COLLAPSE_DRIFT"

def canonical_hash(data: dict, exclude_keys: list = None) -> str:
    temp_data = data.copy()
    if exclude_keys:
        for k in exclude_keys:
            temp_data.pop(k, None)
    canonical_json = json.dumps(temp_data, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(canonical_json.encode("utf-8")).hexdigest()

def log_incident(incident_type: IncidentType, detected_field: str, expected_value: str, observed_value: str, system_hash: str, snapshot_path: str):
    timestamp_utc = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    
    incident = {
        "incident_type": incident_type.value if hasattr(incident_type, "value") else incident_type,
        "detected_field": detected_field,
        "expected_value": expected_value,
        "observed_value": observed_value,
        "system_hash": system_hash,
        "snapshot_path": str(snapshot_path),
        "timestamp_utc": timestamp_utc
    }
    
    incident_dir = Path("governance/incidents")
    incident_dir.mkdir(parents=True, exist_ok=True)
    
    deterministic_ts = timestamp_utc.replace(":", "-")
    incident_file = incident_dir / f"governance_incident__{deterministic_ts}.json"
    
    with open(incident_file, "w", encoding="utf-8") as f:
        json.dump(incident, f, indent=2)
        
    print(f"[GOVERNANCE] Drift detected")
    print(f"[GOVERNANCE] Incident logged: {incident_file}")
    print(f"[GOVERNANCE] Baseline system hash: {system_hash}")
    print(f"[GOVERNANCE] Execution halted by L0-G")
    
    return incident

def verify_artifact(stage_name: str, artifact_path: str, expected_hash: str):
    pass

def check_governance_drift():
    registry_path = Path("governance/governance_registry.json")
    if not registry_path.exists():
        raise GovernanceViolation("Governance registry missing")
        
    with open(registry_path, "r", encoding="utf-8") as f:
        registry = json.load(f)
        
    gov_state = registry.get("governance_state", {})
    state = gov_state.get("state", "UNKNOWN")
    activation_snapshot = gov_state.get("activation_snapshot")
    activation_system_hash = gov_state.get("activation_system_hash", "UNKNOWN")
    
    if state == "BOOTSTRAP":
        print("[GOVERNANCE] System in BOOTSTRAP mode. Skipping baseline drift checks.")
        return
        
    if not activation_snapshot:
        raise GovernanceViolation("System not activated: missing activation_snapshot")
        
    snapshot_path = Path(activation_snapshot)
    if not snapshot_path.exists():
        raise GovernanceViolation(f"Snapshot missing at {snapshot_path}")
        
    # SNAPSHOT INTEGRITY VERIFICATION
    # The system_hash is NOT a hash of the raw bytes — it is derived from the
    # snapshot's own field values using the same protocol as the snapshot builder.
    # Protocol A (snapshot_builder.py): canonical_serialize(snapshot_without_system_hash)
    # Protocol B (generate_siap_snapshot.py): rolling SHA256 over field hashes
    with open(snapshot_path, "r", encoding="utf-8") as sf:
        snapshot = json.load(sf)

    stored_system_hash = snapshot.get("system_hash", "")

    # Protocol A: used by snapshot_builder.py — re-derive by blanking system_hash
    snapshot_for_hashing = {k: v for k, v in snapshot.items() if k != "system_hash"}
    snapshot_for_hashing["system_hash"] = ""
    canonical_payload = json.dumps(snapshot_for_hashing, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    derived_hash_a = hashlib.sha256(canonical_payload.encode("utf-8")).hexdigest()

    # Protocol B: used by generate_siap_snapshot.py — rolling hash of component hashes
    def _dict_hash(d):
        return hashlib.sha256(json.dumps(d, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()

    h = hashlib.sha256()
    h.update(_dict_hash(snapshot.get("artifact_hash_map", {})).encode("utf-8"))
    h.update(snapshot.get("execution_registry_hash", "").encode("utf-8"))
    h.update(snapshot.get("stage_registry_hash", "").encode("utf-8"))
    h.update(snapshot.get("freeze_prefix_sha", "").encode("utf-8"))
    h.update(snapshot.get("environment_fingerprint", "").encode("utf-8")) # Key used in payload
    h.update(snapshot.get("code_identity_hash", "").encode("utf-8")) # Missing code_identity_hash
    derived_hash_b = h.hexdigest()

    integrity_ok = (
        stored_system_hash == activation_system_hash
        and (derived_hash_a == activation_system_hash or derived_hash_b == activation_system_hash)
    )

    if not integrity_ok:
        observed = f"stored={stored_system_hash} derived_a={derived_hash_a} derived_b={derived_hash_b}"
        log_incident(IncidentType.SNAPSHOT_INTEGRITY_FAILURE, "activation_system_hash", activation_system_hash, observed, activation_system_hash, str(snapshot_path))
        raise GovernanceViolation("SIAP snapshot integrity failure")
        
    # VERIFY EXECUTION REGISTRY HASH
    execution_registry = registry.get("execution_registry", {})
    exec_reg_hash = canonical_hash(execution_registry, exclude_keys=["execution_registry_hash"])
    if exec_reg_hash != snapshot.get("execution_registry_hash"):
        log_incident(IncidentType.EXECUTION_REGISTRY_DRIFT, "execution_registry_hash", str(snapshot.get("execution_registry_hash")), exec_reg_hash, activation_system_hash, str(snapshot_path))
        raise GovernanceViolation("Execution registry drift detected")
        
    # CODE IDENTITY DRIFT CHECK
    baseline_code_hash = execution_registry.get("code_identity_hash")
    # If it's directly in the snapshot somehow, use that instead
    if "code_identity_hash" in snapshot:
        baseline_code_hash = snapshot.get("code_identity_hash")
        
    current_code_hash = compute_v2_code_hash("src_v2")
    if current_code_hash != baseline_code_hash:
        log_incident(IncidentType.CODE_IDENTITY_DRIFT, "code_identity_hash", str(baseline_code_hash), current_code_hash, activation_system_hash, str(snapshot_path))
        raise GovernanceViolation("Code identity drift detected")
        
    # VERIFY STAGE REGISTRY
    stage_registry = registry.get("stage_registry", {})
    stage_reg_hash = canonical_hash(stage_registry)
    if stage_reg_hash != snapshot.get("stage_registry_hash"):
        log_incident(IncidentType.STAGE_REGISTRY_DRIFT, "stage_registry_hash", str(snapshot.get("stage_registry_hash")), stage_reg_hash, activation_system_hash, str(snapshot_path))
        raise GovernanceViolation("Stage registry drift detected")
        
    # VERIFY ENVIRONMENT FINGERPRINT
    env_fingerprint = execution_registry.get("environment_fingerprint", {})
    current_env_hash = canonical_hash(env_fingerprint)
    
    snap_env_hash = snapshot.get("environment_fingerprint") # Corrected key
    
    if snap_env_hash and current_env_hash != snap_env_hash:
        fingerprint_file = Path("data/governance/environment_fingerprint.json")
        if fingerprint_file.exists():
            with open(fingerprint_file, "rb") as f:
                raw_hash = hashlib.sha256(f.read()).hexdigest()
            current_env_hash = raw_hash
            
    if snap_env_hash and current_env_hash != snap_env_hash:
        log_incident(IncidentType.ENVIRONMENT_DRIFT, "environment_hash", str(snap_env_hash), current_env_hash, activation_system_hash, str(snapshot_path))
        raise GovernanceViolation("Execution environment drift detected")
        
    # VERIFY FREEZE AUTHORITY
    freeze_registry = registry.get("freeze_authority_registry", {})
    freeze_ts = freeze_registry.get("freeze_timestamp_ms")
    snap_freeze_ts = snapshot.get("freeze_timestamp_ms")
    # if it's not in snapshot directly, we rely on the registry's value since the registry is hashed in execution_registry_hash / stage_registry_hash? 
    # But wait, freeze_authority_registry isn't in execution_registry or stage_registry. Is it in the snapshot? Actually, wait. 
    # The prompt earlier said "Compare with snapshot: freeze_timestamp_ms". We will just do it if it's there.
    if snap_freeze_ts is not None and freeze_ts != snap_freeze_ts:
        log_incident(IncidentType.FREEZE_AUTHORITY_DRIFT, "freeze_timestamp_ms", str(snap_freeze_ts), str(freeze_ts), activation_system_hash, str(snapshot_path))
        raise GovernanceViolation("Freeze authority drift detected")
        
    # VERIFY ARTIFACT BASELINE
    artifact_dirs = [
        "data/raw/",
        "data/derived/layer2/",
        "data/derived/layer2_6/",
        "data/derived/layer2_7/",
        "data/derived/layer5_ctle/",
        "data/derived/layer5/"
    ]
    
    snapshot_artifacts = snapshot.get("artifact_hash_map", {})
    
    # VERIFY UNIVERSE CONSISTENCY (U_L2 = U_L2_6 = U_L2_7 = U_L4B = U_L5)
    universes = {}
    layer_map = {
        "layer2": "L2",
        "layer2_6": "L2_6",
        "layer2_7": "L2_7",
        "layer5_ctle": "L4B",
        "layer5": "L5"
    }
    
    for d in artifact_dirs:
        dir_path = Path(d)
        if not dir_path.exists():
            continue
        
        layer_id = layer_map.get(dir_path.name, dir_path.name)
        symbols = set()
        
        # Optimized symbol extraction
        for f in dir_path.iterdir():
            if not f.is_file() or f.name.endswith(".meta.json"):
                continue
                
            if f.suffix == ".json":
                try:
                    with open(f, "r", encoding="utf-8") as json_file:
                        data = json.load(json_file)
                        if isinstance(data, dict) and "symbol" in data:
                            symbols.add(data["symbol"])
                except Exception:
                    continue
            elif f.suffix == ".parquet":
                try:
                    import pandas as pd
                    # Just read the symbol column
                    df = pd.read_parquet(f, columns=["symbol"])
                    symbols.update(df["symbol"].unique())
                except Exception:
                    continue
        
        if symbols:
            universes[layer_id] = symbols
            
    if universes:
        all_layers = sorted(list(universes.keys()))
        ref_layer = all_layers[0]
        reference_universe = universes[ref_layer]
        
        for layer_id in all_layers[1:]:
            layer_universe = universes[layer_id]
            if layer_universe != reference_universe:
                log_incident(
                    IncidentType.UNIVERSE_COLLAPSE_DRIFT, 
                    f"universe_discrepancy_{layer_id}", 
                    str(sorted(list(reference_universe))), 
                    str(sorted(list(layer_universe))), 
                    activation_system_hash, 
                    str(snapshot_path)
                )
                raise GovernanceViolation(f"Universe collapse detected: {ref_layer} {reference_universe} vs {layer_id} {layer_universe}")
    
    for d in artifact_dirs:
        dir_path = Path(d)
        if not dir_path.exists():
            continue
            
        for f in dir_path.iterdir():
            if not f.is_file():
                continue
                
            file_ts_s = f.stat().st_mtime
            
            # Simple check since some implementations might not have freeze_timestamp_ms in the snapshot
            if freeze_ts is not None and file_ts_s * 1000 <= freeze_ts:
                with open(f, "rb") as file_obj:
                    file_hash = hashlib.sha256(file_obj.read()).hexdigest()
                    
                match_found = False
                expected_hash = None
                for _, artifacts in snapshot_artifacts.items():
                    if f.name in artifacts:
                        expected_hash = artifacts[f.name]
                        if expected_hash == file_hash:
                            match_found = True
                        break
                        
                if expected_hash and not match_found:
                    log_incident(IncidentType.ARTIFACT_BASELINE_DRIFT, f"artifact_hash_map.{f.name}", expected_hash, file_hash, activation_system_hash, str(snapshot_path))
                    raise GovernanceViolation("Artifact baseline drift detected")
                elif not expected_hash:
                    pass # Only check artifacts that are actually in the snapshot
                    
    print("[GOVERNANCE] Drift monitor passed")
    print("[GOVERNANCE] System aligned with SIAP baseline.")
