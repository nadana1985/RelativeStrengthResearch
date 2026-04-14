import os
import json
import hashlib
import numpy as np
import pandas as pd

def compute_canonical_prefix_hash(parquet_path: str, freeze_timestamp_ms: int) -> str:
    df = pd.read_parquet(parquet_path)
    prefix_df = df[df['date'] <= freeze_timestamp_ms].copy()
    
    # Immutable canonical order per ARTIFACT_CONTRACTS_v3.0
    canonical_columns = [
        'date', 'open', 'high', 'low', 'close', 
        'structural_state', 'swing_high_flag', 'swing_low_flag'
    ]
    prefix_df = prefix_df[canonical_columns]
    
    # Format floats strictly with repr()
    for col in ['open', 'high', 'low', 'close']:
        prefix_df[col] = prefix_df[col].apply(lambda x: repr(x) if not pd.isna(x) else 'nan')
        
    csv_bytes = prefix_df.to_csv(
        index=False, 
        sep=',', 
        lineterminator='\n',
        quoting=3 # csv.QUOTE_NONE
    ).encode('utf-8')
    
    return hashlib.sha256(csv_bytes).hexdigest()

def compute_full_artifact_hash(parquet_path: str) -> str:
    with open(parquet_path, 'rb') as f:
        file_bytes = f.read()
    return hashlib.sha256(file_bytes).hexdigest()

def compute_determinism_scope_hash(numpy_version: str, python_version: str, os_environment: str, container_sha: str, universe_snapshot_hash: str) -> str:
    scope = {
        "container_sha": container_sha,
        "numpy_version": numpy_version,
        "os_environment": os_environment,
        "python_version": python_version,
        "universe_snapshot_hash": universe_snapshot_hash
    }
    
    serialized = json.dumps(scope, sort_keys=True, separators=(',', ':')).encode('utf-8')
    return hashlib.sha256(serialized).hexdigest()

def compute_code_identity_hash(layer_dir: str) -> str:
    # Recursively find all tracked python core/enforcement scripts, sorting ascending
    filepaths = []
    for root, _, files in os.walk(layer_dir):
        if '__pycache__' in root:
            continue
        for file in files:
            if file.endswith('.py'):
                filepaths.append(os.path.join(root, file))
                
    filepaths.sort()
    
    hasher = hashlib.sha256()
    for path in filepaths:
        with open(path, 'rb') as f:
            content = f.read()
            # Explicitly read exact UTF-8, normalize LF
            text = content.decode('utf-8').replace('\r\n', '\n')
            hasher.update(text.encode('utf-8'))
            
    return hasher.hexdigest()
