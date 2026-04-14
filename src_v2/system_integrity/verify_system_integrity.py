import hashlib
import json
import pathlib
import sys
from datetime import datetime

# Authoritative Constants
GOVERNANCE_REGISTRY_PATH = "governance/governance_registry.json"
SNAPSHOT_PREFIX = "siap_snapshot__"
SNAPSHOT_DIR = "governance/snapshots"

# Artifact Mapping Configuration
ARTIFACT_MAP = {
    "RAW_L1": {"dir": "data/raw_production", "prefix": "raw__", "ext": ".json"},
    "RS_L2": {"dir": "data/derived/layer2", "prefix": "rs_output__", "ext": ".json"},
    "STRUCTURAL_L2_6": {"dir": "data/derived/layer2_6", "prefix": "structural_state__", "ext": ".parquet"},
    "METRIC_L2_7": {"dir": "data/derived/layer2_7", "prefix": "metric_output__", "ext": ".parquet"},
    "CTLE_L4B": {"dir": "data/derived/layer5_ctle", "prefix": "results__", "ext": ".parquet"},
    "FINAL_RANKING_L5": {"dir": "data/derived/layer5", "prefix": "final_ranking__", "ext": ".parquet"},
}

def canonical_serialize(obj: dict) -> str:
    """Produces deterministic JSON serialization."""
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)

def compute_sha256(data: str) -> str:
    """Computes SHA256 of string content."""
    return hashlib.sha256(data.encode("utf-8")).hexdigest()

def compute_file_sha256(file_path: pathlib.Path) -> str:
    """Computes SHA256 of file content in chunks."""
    sha256 = hashlib.sha256()
    with open(file_path, "rb") as f:
        while chunk := f.read(8192):
            sha256.update(chunk)
    return sha256.hexdigest()

def verify_governance_registry():
    """CHECK 1 - Governance Registry Integrity."""
    path = pathlib.Path(GOVERNANCE_REGISTRY_PATH)
    if not path.exists():
        print(f"[ERROR] governance registry missing at {path}")
        sys.exit(1)
    
    try:
        with open(path, "r", encoding="utf-8") as f:
            registry = json.load(f)
    except Exception as e:
        print(f"[ERROR] failed to load governance registry: {e}")
        sys.exit(1)
    
    # Required fields
    required = ["registry_hash", "constitution_version_registry", "execution_registry", "stage_registry"]
    for field in required:
        if field not in registry:
            print(f"[ERROR] registry missing required field: {field}")
            sys.exit(1)
            
    # Verify Self-Hash
    stored_hash = registry["registry_hash"]
    temp_reg = registry.copy()
    temp_reg["registry_hash"] = ""
    computed_hash = compute_sha256(canonical_serialize(temp_reg))
    
    if computed_hash != stored_hash:
        print(f"[ERROR] governance registry hash mismatch. Stored: {stored_hash}, Computed: {computed_hash}")
        sys.exit(1)
        
    print("[INFO] governance registry verified")
    return registry

def load_latest_siap_snapshot():
    """CHECK 5 - SIAP Snapshot Selection and Validation."""
    snapshot_dir = pathlib.Path(SNAPSHOT_DIR)
    if not snapshot_dir.exists():
        print(f"[ERROR] snapshot directory missing at {snapshot_dir}")
        sys.exit(1)
        
    # User specified siap_snapshot__ prefix
    snapshots = list(snapshot_dir.glob(f"{SNAPSHOT_PREFIX}*.json"))
    
    # Fallback to system_snapshot__ only if no siap_ snapshots found (for transitional support)
    if not snapshots:
        snapshots = list(snapshot_dir.glob("system_snapshot__*.json"))
        
    if not snapshots:
        print(f"[ERROR] no SIAP snapshots found with prefix {SNAPSHOT_PREFIX}")
        sys.exit(1)
        
    # Hardening Suggestion #1: Deterministic selection via snapshot_time field
    snapshot_payloads = []
    for s_path in snapshots:
        try:
            with open(s_path, "r", encoding="utf-8") as f:
                payload = json.load(f)
                time_val = payload.get("snapshot_time")
                if time_val is None:
                    # If field is missing, this snapshot is invalid for selection in Phase-5
                    continue
                snapshot_payloads.append((time_val, s_path, payload))
        except Exception:
            continue
            
    if not snapshot_payloads:
         print("[ERROR] no snapshots found with mandatory 'snapshot_time' field")
         sys.exit(1)
         
    # Sort by snapshot_time descending
    snapshot_payloads.sort(key=lambda x: x[0], reverse=True)
    latest_time, latest_path, latest_payload = snapshot_payloads[0]
    
    # Check 5 Integrity: filename hash matches system_hash field
    filename_hash = latest_path.stem.split("__")[-1]
    
    if "system_hash" not in latest_payload:
        print(f"[ERROR] snapshot {latest_path.name} missing 'system_hash' field")
        sys.exit(1)
    
    stored_system_hash = latest_payload["system_hash"]
    if stored_system_hash != filename_hash:
        print(f"[ERROR] filename hash mismatch. Filename: {filename_hash}, Field: {stored_system_hash}")
        sys.exit(1)
        
    # Recompute system_hash from payload (clearing the field for computation)
    temp_payload = latest_payload.copy()
    temp_payload["system_hash"] = ""
    computed_system_hash = compute_sha256(canonical_serialize(temp_payload))
    
    if computed_system_hash != stored_system_hash:
        print(f"[ERROR] SIAP snapshot recomputed hash mismatch. Stored: {stored_system_hash}, Computed: {computed_system_hash}")
        sys.exit(1)
        
    print("[INFO] SIAP snapshot verified")
    return latest_payload

def main():
    # 1. Governance Registry
    registry = verify_governance_registry()
    
    # 5. SIAP Snapshot (Loaded early to get baseline hashes)
    snapshot = load_latest_siap_snapshot()
    
    # 2. Execution Registry Hash
    exec_reg = registry["execution_registry"]
    computed_exec_hash = compute_sha256(canonical_serialize(exec_reg))
    expected_exec_hash = snapshot.get("execution_registry_hash")
    
    if computed_exec_hash != expected_exec_hash:
        print(f"[ERROR] execution registry hash mismatch. Expected: {expected_exec_hash}, Computed: {computed_exec_hash}")
        sys.exit(1)
    print("[INFO] execution registry verified")
    
    # 3. Environment Fingerprint
    # Extracted from execution_registry as per instruction
    env_fingerprint = exec_reg.get("environment_fingerprint")
    if not env_fingerprint:
        print("[ERROR] environment fingerprint missing in execution registry")
        sys.exit(1)
        
    computed_env_hash = compute_sha256(canonical_serialize(env_fingerprint))
    expected_env_hash = snapshot.get("environment_hash")
    
    if computed_env_hash != expected_env_hash:
        print(f"[ERROR] environment fingerprint mismatch. Expected: {expected_env_hash}, Computed: {computed_env_hash}")
        sys.exit(1)
    print("[INFO] environment fingerprint verified")
    
    # 4. Artifact Lineage
    artifact_hash_map = snapshot.get("artifact_hash_map", {})
    if not artifact_hash_map:
        print("[ERROR] artifact hash map missing in SIAP snapshot")
        sys.exit(1)
        
    for key, expected_hash in artifact_hash_map.items():
        if expected_hash == "MISSING":
            print(f"[ERROR] artifact {key} not found (marked MISSING in snapshot)")
            sys.exit(1)
            
        config = ARTIFACT_MAP.get(key)
        if not config:
            print(f"[ERROR] unknown artifact key: {key}")
            sys.exit(1)
            
        # Locate artifact file
        artifact_dir = pathlib.Path(config["dir"])
        if not artifact_dir.exists():
            print(f"[ERROR] artifact directory {artifact_dir} missing for {key}")
            sys.exit(1)
            
        # Find file with matching hash or prefix
        # Pattern: {prefix}{hash}{ext} or just scanning
        candidates = list(artifact_dir.glob(f"*{expected_hash}*{config['ext']}"))
        
        if not candidates:
            # Fallback to scanning for the hash inside the file if naming is not content-addressable yet
            # but ARTIFACT_CONTRACTS says it is.
            print(f"[ERROR] artifact {key} not found on disk with hash {expected_hash}")
            sys.exit(1)
            
        artifact_file = candidates[0]
        actual_hash = compute_file_sha256(artifact_file)
        
        if actual_hash != expected_hash:
            print(f"[ERROR] artifact {key} integrity failure. File: {artifact_file}, Computed: {actual_hash}")
            sys.exit(1)
            
    print("[INFO] artifact lineage verified")
    print("[SUCCESS] system integrity validated")

if __name__ == "__main__":
    main()
