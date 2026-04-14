import json
import os
import sys
import hashlib
from pathlib import Path
from datetime import datetime, timezone

# Project Root Setup
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src_v2.layer0_g.registry_validator import compute_registry_hash
from src_v2.system_integrity.code_hasher import compute_v2_code_hash

def main():
    print("Initializing Bootstrap Registry...")
    
    registry_path = PROJECT_ROOT / "governance" / "governance_registry.json"
    
    # 1. Define Stage Registry (Manual contract versions)
    stage_registry = {
        "LAYER1": {
            "contract_version": "v1.2",
            "script": "src_v2/layer1/l1_governance_pipeline.py",
            "artifact_path": "data/raw_production/"
        },
        "LAYER2": {
            "contract_version": "v1.0",
            "script": "src_v2/layer2/orchestrator_entry.py",
            "artifact_path": "data/derived/layer2/"
        },
        "LAYER2_6": {
            "contract_version": "v1.0",
            "script": "src_v2/layer2_6/orchestrator_entry.py",
            "artifact_path": "data/derived/layer2_6/"
        },
        "LAYER2_7": {
            "contract_version": "v1.0",
            "script": "src_v2/layer2_7/orchestrator_entry.py",
            "artifact_path": "data/derived/layer2_7/"
        },
        "LAYER4B": {
            "contract_version": "v2.1",
            "script": "src_v2/layer4b/orchestrator_entry.py",
            "artifact_path": "data/derived/layer5_ctle/"
        },
        "LAYER5": {
            "contract_version": "v1.0",
            "script": "src_v2/layer5/run_layer5_production.py",
            "artifact_path": "data/derived/layer5/"
        }
    }
    
    # 2. Define Execution Registry (Environment Fingerprint)
    # We should detect the current environment or copy from the old one.
    # For now, we use a standard structure that orchestrator_entry scripts expect.
    
    # Actually, we can just fetch the environment fingerprint if it exists.
    fp_path = PROJECT_ROOT / "data" / "governance" / "environment_fingerprint.json"
    if fp_path.exists():
        with open(fp_path, "r") as f:
            env_fp = json.load(f)
    else:
        env_fp = {"platform": "Bootstrap"} # Minimal
        
    execution_registry = {
        "code_identity_hash": compute_v2_code_hash("src_v2"),
        "environment_fingerprint": env_fp,
        "execution_registry_hash": "INITIALIZING"
    }
    
    # 3. Compute execution_registry_hash
    def canonical_hash(data: dict) -> str:
        temp = data.copy()
        temp.pop("execution_registry_hash", None)
        can = json.dumps(temp, sort_keys=True, separators=(",", ":"))
        return hashlib.sha256(can.encode()).hexdigest()
    
    execution_registry["execution_registry_hash"] = canonical_hash(execution_registry)
    
    # 4. Bootstrap Registry Payload
    registry = {
        "constitution_version_registry": "v2.0",
        "stage_registry": stage_registry,
        "execution_registry": execution_registry,
        "freeze_authority_registry": {"freeze_timestamp_ms": 1742256000000},
        "environment_hash": hashlib.sha256(json.dumps(env_fp, sort_keys=True, separators=(",", ":")).encode()).hexdigest(),
        "artifact_hash_map": {k: "MISSING" for k in stage_registry.keys()},
        "governance_state": {
            "state": "BOOTSTRAP",
            "activation_timestamp_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "activation_snapshot": None,
            "activation_system_hash": None
        },
        "siap_snapshot_registry": [],
        "registry_hash": ""
    }
    
    # 5. Compute Registry Hash
    registry["registry_hash"] = compute_registry_hash(registry)
    
    # 6. Save
    registry_path.parent.mkdir(parents=True, exist_ok=True)
    with open(registry_path, "w", encoding="utf-8") as f:
        json.dump(registry, f, indent=4, sort_keys=True)
        
    print(f"Registry initialized at {registry_path} (Hash: {registry['registry_hash']})")

if __name__ == "__main__":
    main()
