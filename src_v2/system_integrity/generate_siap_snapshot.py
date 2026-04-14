import os
import json
import glob
import hashlib
import sys
import platform
import pandas as pd
import datetime

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from src_v2.system_integrity.code_hasher import compute_v2_code_hash

def get_file_hash(path: str) -> str:
    sha256 = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(8192):
            sha256.update(chunk)
    return sha256.hexdigest()

def dict_hash(d: dict) -> str:
    serialized = json.dumps(d, sort_keys=True, separators=(',', ':'))
    return hashlib.sha256(serialized.encode('utf-8')).hexdigest()

def get_artifact_hash_map():
    artifact_hash_map = {}
    
    layers = {
        "LAYER1":   {"pattern": "data/raw_production/*.json", "aggregate": True},
        "LAYER2":   {"pattern": "data/derived/layer2/rs_output__*.json", "aggregate": True},
        "LAYER2_6": {"pattern": "data/derived/layer2_6/structural_state__*.json", "aggregate": True},
        "LAYER2_7": {"pattern": "data/derived/layer2_7/metric_output__*.json", "aggregate": True},
        "LAYER2_8": {"pattern": "data/derived/layer2_8_extremes/extremes__*.json", "aggregate": True},
        "LAYER4B":  {"pattern": "data/derived/layer5_ctle/results__*.parquet", "aggregate": False, "logical": "L4B"},
        "LAYER5":   {"pattern": "data/derived/layer5/final_ranking__*.parquet", "aggregate": False, "logical": "L5"},
    }

    # Load registry for alignment
    registry_path = os.path.join(PROJECT_ROOT, "governance", "governance_registry.json")
    with open(registry_path, "r", encoding="utf-8") as f:
        registry = json.load(f)

    for layer, cfg in layers.items():
        files = sorted(glob.glob(os.path.join(PROJECT_ROOT, cfg["pattern"])))
        files = [f for f in files if not f.endswith(".meta.json")]
        
        artifact_hash_map[layer] = {}
        
        if cfg.get("aggregate"):
            for f in files:
                fname = os.path.basename(f)
                artifact_hash_map[layer][fname] = get_file_hash(f)
        elif cfg.get("logical") == "L4B":
            from src_v2.layer4b.artifact import compute_artifact_sha256
            if files:
                df = pd.read_parquet(files[0])
                # We use the logical hash as the single entry for the layer
                artifact_hash_map[layer][os.path.basename(files[0])] = compute_artifact_sha256(df)
        elif cfg.get("logical") == "L5":
            if files:
                artifact_hash_map[layer][os.path.basename(files[0])] = get_file_hash(files[0])
        
    return artifact_hash_map

def get_registry_info():
    registry_path = os.path.join(PROJECT_ROOT, "governance", "governance_registry.json")
    with open(registry_path, "r", encoding="utf-8") as f:
        registry = json.load(f)
        
    exec_reg_hash = registry.get("execution_registry", {}).get("execution_registry_hash", "UNKNOWN")
    stage_reg = registry.get("stage_registry", {})
    stage_reg_hash = dict_hash(stage_reg)
    
    # Load correct freeze config
    window_path = os.path.join(PROJECT_ROOT, "data", "governance", "DATA_WINDOW_v2.0.json")
    with open(window_path, "r", encoding="utf-8") as f:
        freeze_ts_ms = json.load(f).get("freeze_timestamp_ms", 0)
    
    return exec_reg_hash, stage_reg_hash, freeze_ts_ms

def compute_freeze_prefix_hash(freeze_ts_ms: int):
    """
    Computes a collective freeze prefix hash by combining the deterministic hashes 
    of all frozen records across all artifacts.
    """
    collective_hasher = hashlib.sha256()
    
    # helper for L1, L2
    def hash_json_records(files, time_key):
        for f in sorted(files):
            with open(f, 'r', encoding='utf-8') as fh:
                records = json.load(fh)
                if isinstance(records, dict):
                     # L2 format: records['data'] contains the series
                     data_list = records.get('data', [])
                     filtered = [r for r in data_list if r.get(time_key, 0) <= freeze_ts_ms]
                else:
                     filtered = [r for r in records if r.get(time_key, 0) <= freeze_ts_ms]
                collective_hasher.update(dict_hash(filtered).encode('utf-8'))
                
    # helper for L2.6, L2.7
    def hash_json_arrays(files):
        for f in sorted(files):
            with open(f, 'r', encoding='utf-8') as fh:
                data = json.load(fh)
                ts = data.get('timestamps', [])
                valid_idx = [i for i, t in enumerate(ts) if t <= freeze_ts_ms]
                
                filtered_data = {}
                for k, v in data.items():
                    if isinstance(v, list) and len(v) == len(ts):
                        filtered_data[k] = [v[i] for i in valid_idx]
                    else:
                        filtered_data[k] = v
                collective_hasher.update(dict_hash(filtered_data).encode('utf-8'))
                
    # L1
    l1_files = [f for f in glob.glob(os.path.join(PROJECT_ROOT, "data/raw_production/*.json")) if not f.endswith(".meta.json")]
    hash_json_records(l1_files, "open_time")
    
    # L2
    l2_files = [f for f in glob.glob(os.path.join(PROJECT_ROOT, "data/derived/layer2/rs_output__*.json")) if not f.endswith(".meta.json")]
    hash_json_records(l2_files, "date_ms")
    
    # L2.6
    l2_6_files = [f for f in glob.glob(os.path.join(PROJECT_ROOT, "data/derived/layer2_6/structural_state__*.json")) if not f.endswith(".meta.json")]
    hash_json_arrays(l2_6_files)
    
    # L2.7
    l2_7_files = [f for f in glob.glob(os.path.join(PROJECT_ROOT, "data/derived/layer2_7/metric_output__*.json")) if not f.endswith(".meta.json")]
    hash_json_arrays(l2_7_files)
    
    # L4B
    l4b_files = glob.glob(os.path.join(PROJECT_ROOT, "data/derived/layer5_ctle/results__*.parquet"))
    for f in sorted(l4b_files):
        df = pd.read_parquet(f)
        df['date_ms'] = pd.to_datetime(df['date']).astype('int64') // 10**6
        filtered = df[df['date_ms'] <= freeze_ts_ms].drop(columns=['date_ms']).to_dict(orient='records')
        collective_hasher.update(dict_hash(filtered).encode('utf-8'))
        
    # L5
    l5_files = glob.glob(os.path.join(PROJECT_ROOT, "data/derived/layer5/final_ranking__*.parquet"))
    for f in sorted(l5_files):
        df = pd.read_parquet(f)
        df['date_ms'] = pd.to_datetime(df['date']).astype('int64') // 10**6
        filtered = df[df['date_ms'] <= freeze_ts_ms].drop(columns=['date_ms']).to_dict(orient='records')
        collective_hasher.update(dict_hash(filtered).encode('utf-8'))
        
    return collective_hasher.hexdigest()

def get_environment_fingerprint():
    registry_path = os.path.join(PROJECT_ROOT, "governance", "governance_registry.json")
    with open(registry_path, "r", encoding="utf-8") as f:
        registry = json.load(f)
    env_hash = registry.get("environment_hash")
    if not env_hash:
        raise ValueError("Registry missing 'environment_hash'")
    return env_hash

def generate_siap():
    print("Generating SIAP Snapshot...")
    
    # Step 1
    artifact_hash_map = get_artifact_hash_map()
    
    # Step 2 & 3
    exec_reg_hash, stage_reg_hash, freeze_ts_ms = get_registry_info()
    
    # Step 4
    freeze_prefix_sha = compute_freeze_prefix_hash(freeze_ts_ms)
    
    # Step 5
    env_hash = get_environment_fingerprint()
    code_hash = compute_v2_code_hash("src_v2")
    
    # Step 6
    system_hasher = hashlib.sha256()
    system_hasher.update(dict_hash(artifact_hash_map).encode('utf-8'))
    system_hasher.update(exec_reg_hash.encode('utf-8'))
    system_hasher.update(stage_reg_hash.encode('utf-8'))
    system_hasher.update(freeze_prefix_sha.encode('utf-8'))
    system_hasher.update(env_hash.encode('utf-8'))
    system_hasher.update(code_hash.encode('utf-8'))
    
    system_hash = system_hasher.hexdigest()
    
    # Load registry for state context
    registry_path = os.path.join(PROJECT_ROOT, "governance", "governance_registry.json")
    with open(registry_path, "r", encoding="utf-8") as f:
        registry = json.load(f)

    # Step 7
    snapshot_payload = {
        "system_hash": system_hash,
        "constitution_version": registry.get("constitution_version_registry", "v2.0"),
        "governance_state": registry.get("governance_state", {}).get("state", "TRANSITIONAL"),
        "audit_validated": False,
        "artifact_hash_map": artifact_hash_map,
        "execution_registry_hash": exec_reg_hash,
        "stage_registry_hash": stage_reg_hash,
        "freeze_prefix_sha": freeze_prefix_sha,
        "environment_fingerprint": env_hash,
        "code_identity_hash": code_hash,
        "timestamp_utc": datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")
    }
    
    snap_dir = os.path.join(PROJECT_ROOT, "governance", "snapshots")
    os.makedirs(snap_dir, exist_ok=True)
    
    snap_path = os.path.join(snap_dir, f"system_snapshot__{system_hash}.json")
    with open(snap_path, "w", encoding="utf-8") as f:
        json.dump(snapshot_payload, f, indent=2, sort_keys=True)
        
    print(f"SIAP Snapshot created: {snap_path}")
    print(f"System Hash: {system_hash}")
    return snap_path, system_hash

if __name__ == "__main__":
    generate_siap()
