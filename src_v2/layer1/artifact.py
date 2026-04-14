import os
import json
import hashlib

def compute_artifact_sha256(payload: list) -> str:
    # Deterministic serialization
    canonical = json.dumps(payload, sort_keys=True, separators=(',', ':'))
    return hashlib.sha256(canonical.encode('utf-8')).hexdigest()

def issue_l1_artifact(
    symbol: str,
    records: list,
    target_dir: str,
    source_endpoint: str,
    ingestion_timestamp: str,
    universe_snapshot_version: str,
    schema_version: str,
    environment_fingerprint: str,
    code_identity_hash: str,
    constitution_version: str,
    governance_state: str,
    audit_validated: bool,
    upstream_dependency_hashes: dict = None
):
    from src_v2.layer1.namespace_guard import assert_append_only
    
    if upstream_dependency_hashes is None:
        upstream_dependency_hashes = {}
        
    artifact_sha = compute_artifact_sha256(records)
    
    os.makedirs(target_dir, exist_ok=True)
    
    # Names by Symbol + Hash
    data_filename = f"{symbol}__{artifact_sha}.json"
    meta_filename = f"{symbol}__{artifact_sha}.meta.json"
    
    data_path = os.path.join(target_dir, data_filename)
    meta_path = os.path.join(target_dir, meta_filename)
    
    # Append-only enforcement
    assert_append_only(data_path, artifact_sha, records)
    
    sidecar_payload = {
        "symbol": symbol,
        "artifact_sha256": artifact_sha,
        "source_endpoint": source_endpoint,
        "ingestion_timestamp": ingestion_timestamp,
        "universe_snapshot_version": universe_snapshot_version,
        "schema_version": schema_version,
        "environment_fingerprint": environment_fingerprint,
        "code_identity_hash": code_identity_hash,
        "constitution_version": constitution_version,
        "governance_state": governance_state,
        "audit_validated": audit_validated,
        "upstream_dependency_hashes": upstream_dependency_hashes
    }
    
    # Write Payload
    with open(data_path, 'w') as f:
        json.dump(records, f, indent=2, sort_keys=True)
        
    # Write Sidecar
    with open(meta_path, 'w') as f:
        json.dump(sidecar_payload, f, indent=2, sort_keys=True)
        
    return data_path, meta_path
