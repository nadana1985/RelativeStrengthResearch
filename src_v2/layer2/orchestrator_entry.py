import os
import sys
import json
import datetime
import numpy as np
from pathlib import Path

# Add project root to sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src_v2.layer2.pipeline import run_layer2_full

def _get_project_root():
    return PROJECT_ROOT

def validate_execution_authority():
    execution_mode = os.environ.get("EXECUTION_MODE", "development")
    token = os.environ.get("_GOVERNANCE_ORCHESTRATOR_TOKEN")
    
    if not token and execution_mode == "production":
        raise RuntimeError("FATAL: Direct script execution prohibited in production.")
        
    root = _get_project_root()
    registry_path = os.path.join(root, 'governance', 'governance_registry.json')
    
    if not os.path.exists(registry_path):
        raise FileNotFoundError(f"Governance registry missing at {registry_path}")
        
    with open(registry_path, 'r', encoding='utf-8') as f:
        registry = json.load(f)
        
    l2_stage = registry.get("stage_registry", {}).get("LAYER2")
    if not l2_stage:
        raise PermissionError("LAYER2 not structurally mapped in stage_registry.")
        
    return registry

def load_l1_artifact(path):
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)

def _get_ts(r):
    # Handles schema dualism: 'ts' (legacy/suffixed) vs 'open_time' (unsuffixed)
    if "open_time" in r:
        return int(r["open_time"])
    if "ts" in r:
        return int(r["ts"])
    raise KeyError(f"No timestamp field ('open_time' or 'ts') found in record: {r.keys()}")

def main():
    registry = validate_execution_authority()
    
    raw_dir = os.path.join(PROJECT_ROOT, "data", "raw_production")
    target_dir = os.path.join(PROJECT_ROOT, "data", "derived", "layer2")
    os.makedirs(target_dir, exist_ok=True)
    
    # 1. Discover L1 artifacts (Support hashed filenames)
    l1_files = [f for f in os.listdir(raw_dir) if f.endswith(".json") and not f.endswith(".meta.json")]
    
    # 2. Find BTCUSDT as base
    btc_path = None
    btc_artifact_sha = None
    
    for f in l1_files:
        meta_path = os.path.join(raw_dir, f.replace(".json", ".meta.json"))
        if os.path.exists(meta_path):
            with open(meta_path, 'r', encoding='utf-8') as m:
                meta = json.load(m)
                if meta.get("symbol") == "BTCUSDT":
                    btc_path = os.path.join(raw_dir, f)
                    btc_artifact_sha = meta.get("artifact_sha256")
                    break
                    
    if not btc_path:
        print("FATAL: BTCUSDT L1 artifact not found in raw_production.")
        sys.exit(1)
        
    btc_data = load_l1_artifact(btc_path)
    # Convert to list of tuples (ts, close)
    btc_series = [(_get_ts(r), float(r["close"])) for r in btc_data]
    
    # 3. Process each symbol
    for f in l1_files:
        meta_path = os.path.join(raw_dir, f.replace(".json", ".meta.json"))
        with open(meta_path, 'r', encoding='utf-8') as m:
            meta = json.load(m)
            symbol = meta.get("symbol")
        
        if symbol == "BTCUSDT":
            print(f"Skipping Layer 2 for {symbol} (Base Asset)...")
            continue
            
        print(f"Processing Layer 2 for {symbol}...")
        alt_data = load_l1_artifact(os.path.join(raw_dir, f))
        alt_series = [(_get_ts(r), float(r["close"])) for r in alt_data]
        
        # Extract required metadata from registry
        l2_meta = registry.get("stage_registry", {}).get("LAYER2")
        ex_reg = registry.get("execution_registry", {})
        
        try:
            canonical_json, sha256_hex = run_layer2_full(
                symbol=symbol,
                alt_series=alt_series,
                btc_series=btc_series,
                l1_artifact_sha=meta.get("artifact_sha256"),
                l1_freeze_prefix_sha=meta.get("freeze_prefix_sha"), # May be None
                l1_schema_version=meta.get("schema_version", "v1.0"),
                l1_universe_snapshot_version=meta.get("universe_snapshot_version", "v1.0"),
                l1_environment_fingerprint=meta.get("environment_fingerprint"),
                freeze_timestamp=registry.get("freeze_authority_registry", {}).get("freeze_timestamp_ms"),
                constitution_version=registry.get("constitution_version_registry", "v1.5"),
                governance_state=registry.get("governance_state"),
                environment_fingerprint=json.dumps(ex_reg.get("environment_fingerprint"), sort_keys=True),
                code_identity_hash=ex_reg.get("code_identity_hash"),
                execution_registry_hash=ex_reg.get("execution_registry_hash"),
                dag_identity_hash=registry.get("dag_definition_registry", "PENDING"),
                required_python_version=ex_reg.get("environment_fingerprint", {}).get("python_version"),
                required_numpy_version=ex_reg.get("environment_fingerprint", {}).get("numpy_version")
            )
            
            # Write L2 Artifact
            out_path = os.path.join(target_dir, f"rs_output__{sha256_hex}.json")
            with open(out_path, 'w', encoding='utf-8') as out:
                out.write(canonical_json)
                
            # Write Sidecar (redundant if using v2 serializer but good for transparency)
            meta_out = meta.copy()
            meta_out.update({
                "symbol": symbol,
                "layer": "LAYER2",
                "artifact_sha256": sha256_hex,
                "code_identity_hash": ex_reg.get("code_identity_hash"),
                "timestamp_utc": datetime.datetime.now(datetime.timezone.utc).isoformat()
            })
            with open(out_path.replace(".json", ".meta.json"), 'w', encoding='utf-8') as out_meta:
                json.dump(meta_out, out_meta, indent=2)
                
            print(f"  Saved: {out_path}")
        except AssertionError as e:
            if "RS series is constant" in str(e):
                print(f"  SKIPPING {symbol}: {e}")
                continue
            raise e

if __name__ == "__main__":
    main()
