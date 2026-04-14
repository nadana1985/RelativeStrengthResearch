import os
import json

def assert_append_only(target_path: str, new_sha: str, records: list):
    """
    Enforces that the production ingestion directory is append-only.
    Overwrites are only permitted if the target path is an exact SHA duplicate.
    """
    if os.path.exists(target_path):
        from src_v2.layer1.artifact import compute_artifact_sha256
        with open(target_path, 'r') as f:
            existing = json.load(f)
            
        if len(records) < len(existing):
            raise FileExistsError("Namespace overwrite blocked. New record count is strictly less than existing.")
            
        existing_sha = compute_artifact_sha256(existing)
        prefix_sha = compute_artifact_sha256(records[:len(existing)])
        
        if existing_sha != prefix_sha:
            raise FileExistsError(f"Namespace overwrite blocked. Prefix deterministic failure. Existing SHA {existing_sha} != Prefix SHA {prefix_sha}")

def check_sidecar_exists(artifact_path: str):
    """
    Validation that a sidecar must exist for any written artifact if we read it out,
    but primarily for tests. If missing sidecar -> artifact invalid.
    """
    meta_path = artifact_path.replace('.json', '.meta.json')
    if not os.path.exists(meta_path):
        raise FileNotFoundError(f"Missing mandatory sidecar for artifact {artifact_path}")
        
    return True
