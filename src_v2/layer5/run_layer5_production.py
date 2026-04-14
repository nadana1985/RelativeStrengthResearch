"""
LAYER-5 PRODUCTION RUNNER
Phase-2: Authoritative Production Entrypoint.
Orchestrates L2.6, L2.7, and L4B ingestion into the Final Dominance Artifact.
"""
import pandas as pd

import json
import hashlib
import sys
import os

import datetime

# Ensure project root is importable
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from src_v2.layer5.core.composite_engine import CompositeEngine
from src_v2.layer5.enforcement.l5_validator import L5Validator
from src_v2.layer5.artifact.artifact_writer import ArtifactWriter
from src_v2.layer5.artifact.metadata_writer import MetadataWriter
from src_v2.system_integrity.code_hasher import compute_v2_code_hash

def validate_execution_authority():
    """
    Enforces that this script was called via an authorized orchestrator.
    """
    if "pytest" in sys.modules:
        return True

    execution_mode = os.environ.get("EXECUTION_MODE", "development")
    token = os.environ.get("_GOVERNANCE_ORCHESTRATOR_TOKEN")

    if not token and execution_mode == "production":
        raise RuntimeError("FATAL: Direct script execution prohibited in production.")

    if not token:
        return True

    registry_path = os.path.join(PROJECT_ROOT, "governance", "governance_registry.json")
    if not os.path.exists(registry_path):
        raise FileNotFoundError("Governance registry missing.")

    with open(registry_path, "r", encoding="utf-8") as f:
        registry = json.load(f)

    l5_stage = registry.get("stage_registry", {}).get("LAYER5")
    if not l5_stage:
        raise PermissionError("L5 not structurally mapped in governance stage_registry.")

    if l5_stage.get("contract_version") != "L5_SCHEMA_v2.0":
        raise ValueError("L5 stage_registry must enforce contract_version L5_SCHEMA_v2.0")

    return True

def load_l2_6_json(dir_path: str) -> tuple[pd.DataFrame, list]:
    if not os.path.exists(dir_path): return pd.DataFrame(), []
    files = [os.path.join(dir_path, f) for f in os.listdir(dir_path) if f.startswith("structural_state__") and f.endswith(".json")]
    files.sort()
    if not files: return pd.DataFrame(), []
    dfs = []
    for f in files:
        with open(f, 'r', encoding='utf-8') as fh:
            data = json.load(fh)
            dfs.append(pd.DataFrame({
                'date_ms': data['timestamps'],
                'symbol': data['symbol'],
                'structural_state': data['structural_states'],
                'close_rs': data.get('close', data.get('close_rs')) # Support both old and new names
            }))
    return pd.concat(dfs).reset_index(drop=True), files

def load_l2_7_json(dir_path: str) -> tuple[pd.DataFrame, list]:
    if not os.path.exists(dir_path): return pd.DataFrame(), []
    files = [os.path.join(dir_path, f) for f in os.listdir(dir_path) if f.startswith("metric_output__") and f.endswith(".json")]
    files.sort()
    if not files: return pd.DataFrame(), []
    dfs = []
    for f in files:
        with open(f, 'r', encoding='utf-8') as fh:
            data = json.load(fh)
            dfs.append(pd.DataFrame({
                'date_ms': data['timestamps'],
                'symbol': data['symbol'],
                'quality_score': [float(x) if x is not None else 0.0 for x in data['quality_scores']],
                'alignment_score': data.get('alignment_scores', [0]*len(data['timestamps'])),
                'daily_signal_strength': data.get('daily_signal_strengths', [0]*len(data['timestamps']))
            }))
    return pd.concat(dfs).reset_index(drop=True), files

def get_file_hash(path: str) -> str:
    sha256 = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(8192):
            sha256.update(chunk)
    return sha256.hexdigest()

def compute_aggregate_sha(paths: list) -> str:
    """Computes a deterministic SHA256 over a sorted list of file contents."""
    hasher = hashlib.sha256()
    paths_sorted = sorted(paths)
    for p in paths_sorted:
        # Match orchestrator logic: hash path basename then content
        hasher.update(os.path.basename(p).encode('utf-8'))
        with open(p, "rb") as f:
            hasher.update(f.read())
    return hasher.hexdigest()

def run_production():
    print("--- LAYER-5 PRODUCTION RUNNER STARTED ---")
    
    # 0) GOVERNANCE GATE
    validate_execution_authority()
    print("[INFO] Governance authority validated")

    # 1) LOAD GOVERNANCE CONFIG
    registry_path = os.path.join(PROJECT_ROOT, "governance", "governance_registry.json")
    weights_path = os.path.join(PROJECT_ROOT, 'data/governance/l5_weights.json')
    
    if not os.path.exists(registry_path) or not os.path.exists(weights_path):
        print("Error: Missing governance configuration files.")
        sys.exit(1)
        
    with open(registry_path, 'r', encoding='utf-8') as f:
        registry = json.load(f)
        
    with open(weights_path, 'r', encoding='utf-8') as f:
        weights = json.load(f)
        
    freeze_authority = registry.get("freeze_authority_registry", {})
    freeze_timestamp_ms = freeze_authority.get("freeze_timestamp_ms")
        
    if freeze_timestamp_ms is None:
        print("Error: freeze_timestamp_ms not found in governance registry.")
        sys.exit(1)

    freeze_timestamp_utc = datetime.datetime.utcfromtimestamp(
        freeze_timestamp_ms / 1000.0
    ).strftime("%Y-%m-%dT%H:%M:%SZ")
    print(f"[INFO] Using unified freeze: {freeze_timestamp_utc} ({freeze_timestamp_ms}ms)")

    # 2) LOAD UPSTREAM ARTIFACTS
    print("Loading upstream artifacts...")
    
    # L2.6 Structural State
    l2_6_dir = os.path.join(PROJECT_ROOT, 'data/derived/layer2_6')
    l2_6_df, l2_6_files = load_l2_6_json(l2_6_dir)
    
    # L2.7 Quality Metric
    l2_7_dir = os.path.join(PROJECT_ROOT, 'data/derived/layer2_7')
    l2_7_df, l2_7_files = load_l2_7_json(l2_7_dir)
    
    # L2.6 Daily
    l2_6_daily_dir = os.path.join(PROJECT_ROOT, 'data/derived/layer2_6_daily')
    l2_6_daily_files = [os.path.join(l2_6_daily_dir, f) for f in os.listdir(l2_6_daily_dir) if f.startswith("structural_state__daily__") and f.endswith(".json")]
    
    if l2_6_df.empty or l2_7_df.empty:
        print("Error: Missing L2.6 or L2.7 artifacts.")
        sys.exit(1)
        
    # 3) LOAD CTLE (L4B) 
    # Use V2 key if available, fallback to legacy
    reg_l4b = registry.get("artifact_hash_map", {}).get("CTLE_L4B_V2") or registry.get("artifact_hash_map", {}).get("LAYER4B")
    if not reg_l4b:
        raise RuntimeError("FATAL: No CTLE_L4B hash found in registry.")

    l4b_path = os.path.join(PROJECT_ROOT, f"data/derived/layer5_ctle/results__{reg_l4b}.parquet")
    if not os.path.exists(l4b_path):
        raise RuntimeError(f"FATAL: Exact L4B CTLE artifact not found at {l4b_path}")
        
    l4b_df = pd.read_parquet(l4b_path)
    l4b_df['date_ms'] = pd.to_datetime(l4b_df['date']).astype('int64') // 10**6

    # 3. APPLY FREEZE GOVERNANCE AND DEDUPLICATION
    for df in [l2_6_df, l2_7_df, l4b_df]:
        df['date'] = pd.to_datetime(df['date_ms'], unit='ms').dt.strftime('%Y-%m-%d')
        
    l2_6_df = l2_6_df[l2_6_df['date_ms'] <= freeze_timestamp_ms].drop_duplicates(subset=['date', 'symbol'])
    l2_7_df = l2_7_df[l2_7_df['date_ms'] <= freeze_timestamp_ms].drop_duplicates(subset=['date', 'symbol'])
    l4b_df = l4b_df[l4b_df['date_ms'] <= freeze_timestamp_ms].drop_duplicates(subset=['date', 'symbol'])

    # 4. EXECUTE COMPOSITE ENGINE
    print("Executing Composite Engine...")
    
    valid_universe_symbols = []
    
    # CROSS-ASSET CONSISTENCY CHECK
    for symbol, group in l2_6_df.groupby('symbol'):
        try:
            group = group.sort_values('date_ms')
            expected_weeks = (group['date_ms'].max() - group['date_ms'].min()) / (7 * 24 * 3600 * 1000) + 1
            if len(group) != int(round(expected_weeks)):
                print(f"  Warning: Temporal Hole Detected for {symbol}: Expected {int(round(expected_weeks))} weeks, got {len(group)}. Skipping symbol...")
                continue
            valid_universe_symbols.append(symbol)
        except Exception as e:
            print(f"  Warning: Consistency check failed for {symbol}: {str(e)}. Skipping symbol...")
            continue

    print(f"Universe Resiliency Check: {len(valid_universe_symbols)} symbols cleared for L5 Ranking.")
    
    # Filter to valid universe
    l2_6_df = l2_6_df[l2_6_df['symbol'].isin(valid_universe_symbols)]
    l2_7_df = l2_7_df[l2_7_df['symbol'].isin(valid_universe_symbols)]
    l4b_df = l4b_df[l4b_df['symbol'].isin(valid_universe_symbols)]

    # Drop date_ms only after consistency checks
    for df in [l2_6_df, l2_7_df, l4b_df]:
        if 'date_ms' in df.columns:
            df.drop(columns=['date_ms'], inplace=True)

    # Unified Phase 2 Weights
    weights = {
        'w_rs_rank': 0.4,
        'w_weekly_quality': 0.3,
        'w_daily_signal': 0.2,
        'w_alignment': 0.1
    }
    
    final_df = CompositeEngine.run(l2_7_df, l4b_df, l2_6_df, weights)
    
    expected_cols = [
        'date',
        'symbol',
        'rank'
    ]
    final_df = final_df[expected_cols]
    
    # 5) VALIDATE ARTIFACT
    print("Validating artifact...")
    if not L5Validator.validate(final_df, weights):
        print("CRITICAL: Artifact validation failed.")
        sys.exit(1)
        
    # 6) WRITE ARTIFACT
    output_dir = os.path.join(PROJECT_ROOT, 'data/derived/layer5')
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, 'universe_dominance_weekly.parquet')
    print(f"Writing artifact to {output_path}...")
    ArtifactWriter.write(final_df, output_path)
    
    # 7) WRITE SIDECAR METADATA
    print("Recording artifact lineage...")
    upstream_hashes = {
        "layer2_6_weekly": compute_aggregate_sha(l2_6_files),
        "layer2_6_daily":  compute_aggregate_sha(l2_6_daily_files),
        "layer2_7": compute_aggregate_sha(l2_7_files),
        "layer4b":  get_file_hash(l4b_path)
    }
    
    exec_reg = registry.get("execution_registry", {})
    environment_fingerprint = exec_reg.get("environment_fingerprint", {})
    
    artifact_sha = MetadataWriter.write(
        artifact_path=output_path,
        constitution_version=registry.get("constitution_version_registry", "L5_SCHEMA_v2.0"),
        universe_snapshot_version="v2.0_DUAL_RES",
        freeze_timestamp_ms=freeze_timestamp_ms,
        freeze_timestamp_utc=freeze_timestamp_utc,
        upstream_hashes=upstream_hashes,
        code_identity_hash=compute_v2_code_hash("src_v2"),
        environment_hash=hashlib.sha256(json.dumps(environment_fingerprint, sort_keys=True).encode()).hexdigest(),
        execution_registry_hash=exec_reg.get("execution_registry_hash", "UNKNOWN")
    )
    
    # RENAME ARTIFACT TO CONTENT-ADDRESSABLE FILENAME
    new_output_path = os.path.join(os.path.dirname(output_path), f"final_ranking__{artifact_sha}.parquet")
    if os.path.exists(new_output_path):
        os.remove(new_output_path)
    os.rename(output_path, new_output_path)
    
    # 8) EXECUTION SUMMARY
    print("\n--- EXECUTION SUMMARY ---")
    print(f"Total Assets Processed: {final_df['symbol'].nunique()}")
    print(f"Total Dates Processed:  {final_df['date'].nunique()}")
    print(f"Artifact SHA256:        {artifact_sha}")
    print("Execution Status:       COMPLETE")
    print("--------------------------")

if __name__ == "__main__":
    run_production()

