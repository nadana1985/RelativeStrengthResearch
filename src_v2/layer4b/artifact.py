import os
import json
import hashlib
import pandas as pd

from src_v2.layer4b.governance_state import get_governance_state

def _get_project_root():
    return os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))

def compute_artifact_sha256(df: pd.DataFrame) -> str:
    """Computes a deterministic SHA256 over strict canonical schema bytes."""
    canonical_cols = [
        "date", "symbol", "delta_t", "regime_phase", 
        "event_timestamp", "event_age"
    ]
    
    # Sort for deterministic hashing
    df_sorted = df[canonical_cols].sort_values(["date", "symbol"]).reset_index(drop=True)
    
    # Strictly type for hashing
    df_sorted["date"] = df_sorted["date"].astype(str)
    df_sorted["symbol"] = df_sorted["symbol"].astype(str)
    df_sorted["regime_phase"] = df_sorted["regime_phase"].astype(str)
    for col in ["delta_t", "event_timestamp", "event_age"]:
        df_sorted[col] = df_sorted[col].astype(float)
    
    csv_bytes = df_sorted.to_csv(index=False).encode('utf-8')
    return hashlib.sha256(csv_bytes).hexdigest()

def issue_l4b_artifact(
    df: pd.DataFrame,
    target_dir: str,
    cross_section_input_hash: str,
    upstream_artifact_hashes: dict,
    code_identity_hash: str,
    environment_fingerprint: str,
    constitution_version: str,
    audit_validated: bool,
    freeze_timestamp: str,
    universe_snapshot_version: str,
    sensitivity_registry_version: str,
    execution_registry_hash: str,
    ctle_version: str = "L4B_SCHEMA_v2.0",
    is_production: bool = False
):
    """
    Enforces strict serialization rules, sidecar constraints, and production governance gates.
    """
    
    # 1. Enforce Column Order and Deterministic Sort (MANDATORY BEFORE HASH)
    canonical_cols = [
        "date", "symbol", "delta_t", "regime_phase", 
        "event_timestamp", "event_age"
    ]
    
    # Force deterministic ordering
    df = df.sort_values(["date", "symbol"]).reset_index(drop=True)
    if list(df.columns) != canonical_cols:
        # Check if set matches at least
        if set(df.columns) != set(canonical_cols):
            raise ValueError(f"Schema drift. Expected: {canonical_cols}. Got: {list(df.columns)}")
        # Reorder
        df = df[canonical_cols]
        
    df_out = df.copy()
    
    # 2. Compute Artifact Hash
    artifact_sha = compute_artifact_sha256(df_out)
    
    # 3. Assess Governance State
    gov_meta = get_governance_state()
    gov_state = gov_meta.get("state")
    
    if is_production:
        if gov_state == "Transitional":
            raise PermissionError("Transitional state blocks production namespace writes.")
        if gov_state == "Active" and not audit_validated:
            raise PermissionError("Active state requires audit_validated=True for production.")
            
    # 4. Construct Paths
    os.makedirs(target_dir, exist_ok=True)
    
    parquet_filename = f"results__{artifact_sha}.parquet"
    sidecar_filename = f"results__{artifact_sha}.meta.json"
    
    parquet_path = os.path.join(target_dir, parquet_filename)
    sidecar_path = os.path.join(target_dir, sidecar_filename)
    
    # 5. Overwrite Protection (Append-only strict enforcement)
    if os.path.exists(parquet_path):
        # We allow exactly identical content-addressable overwrites safely,
        # but the prompt says "Reject overwrite unless identical SHA".
        # Because the filename contains the SHA, any file at this exact path 
        # must inherently have this exact SHA (or it was broken).
        # We can just skip or write over knowing it's perfectly identical.
        # But if the filename mismatch the hash (corruption attempt), we abort.
        existing_df = pd.read_parquet(parquet_path)
        existing_sha = compute_artifact_sha256(existing_df)
        if existing_sha != artifact_sha:
            raise FileExistsError(f"Hash collision or overwrite attempt on {parquet_filename}")
    
    # 6. Prepare Sidecar
    payload = {
        "artifact_sha256": artifact_sha,
        "cross_section_input_hash": cross_section_input_hash,
        "upstream_artifact_hashes": upstream_artifact_hashes,
        "code_identity_hash": code_identity_hash,
        "environment_fingerprint": environment_fingerprint,
        "constitution_version": constitution_version,
        "governance_state": gov_state,
        "audit_validated": audit_validated,
        "freeze_timestamp": freeze_timestamp,
        "universe_snapshot_version": universe_snapshot_version,
        "sensitivity_registry_version": sensitivity_registry_version,
        "execution_registry_hash": execution_registry_hash,
        "ctle_version": ctle_version
    }
    
    # Ensure all exist (fail if anything is None/missing in payload keys)
    for k, v in payload.items():
        if v is None:
            raise ValueError(f"Missing mandatory sidecar field: {k}")
            
    # 7. Write strictly
    df_out.to_parquet(parquet_path, index=False)
    
    with open(sidecar_path, 'w') as f:
        json.dump(payload, f, indent=2, sort_keys=True)
        
    return parquet_path, sidecar_path
