import os
import json
import hashlib
from pathlib import Path
from src_v2.system_integrity.snapshot_builder import build_system_snapshot, canonical_serialize, compute_sha256

def validate_snapshot_integrity(snapshot_path: Path):
    """
    Verifies that the snapshot at 'snapshot_path' is internally consistent
    and matches its filename SystemHash.
    """
    if not snapshot_path.exists():
        raise FileNotFoundError(f"Snapshot missing at {snapshot_path}")
        
    with open(snapshot_path, "r", encoding="utf-8") as f:
        snapshot = json.load(f)
        
    # 1. Filename SHA Match
    # Prefixes supported: siap_snapshot__, system_snapshot__ (for backward compatibility)
    filename = snapshot_path.name
    if "__" not in filename:
        raise PermissionError(f"Invalid snapshot filename format: {filename}")
        
    filename_hash = filename.split("__")[-1].split(".")[0]
    
    # 2. Non-recursive Hashing Check
    # We must pop system_hash if it exists to verify the content hash
    payload = snapshot.copy()
    payload.pop("system_hash", None)
    
    computed_hash = compute_sha256(canonical_serialize(payload))
    
    if filename_hash != computed_hash:
        raise PermissionError(f"Snapshot Filename SHA Mismatch. Filename: {filename_hash}, Content: {computed_hash}")
        
    return snapshot, computed_hash

def verify_snapshot_alignment(snapshot: dict, gr: dict):
    """
    Verifies that the snapshot matches the current Governance Registry state.
    """
    if snapshot["constitution_version"] != gr.get("constitution_version_registry"):
        raise PermissionError("Snapshot Constitution Mismatch.")
        
    # execution_registry_hash must match (computed against GR execution_registry)
    ex_reg = gr.get("execution_registry", {})
    expected_ex_reg_hash = compute_sha256(canonical_serialize(ex_reg))
    
    if snapshot["execution_registry_hash"] != expected_ex_reg_hash:
        raise PermissionError(f"Snapshot Execution Registry Mismatch. Expected: {expected_ex_reg_hash}, Snapshot: {snapshot['execution_registry_hash']}")
        
    return True
