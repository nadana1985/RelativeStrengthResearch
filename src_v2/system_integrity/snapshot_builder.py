import os
import json
import hashlib
from pathlib import Path
from datetime import datetime, timezone

def canonical_serialize(obj):
    """
    SIAP-STRICT Serialization Contract.
    - Key sorting ENABLED (for deterministic hashing).
    - Compact separators (",", ":").
    - No ensure_ascii=True (allow UTF-8).
    """
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)

def compute_sha256(data: str) -> str:
    return hashlib.sha256(data.encode("utf-8")).hexdigest()

ARTIFACT_MAP = {
    "RAW_L1": {"dir": "data/raw_production", "prefix": "raw__", "ext": ".json"},
    "RS_L2": {"dir": "data/derived/layer2", "prefix": "rs_output__", "ext": ".json"},
    "STRUCTURAL_L2_6": {"dir": "data/derived/layer2_6", "prefix": "structural_state__", "ext": ".parquet"},
    "METRIC_L2_7": {"dir": "data/derived/layer2_7", "prefix": "metric_output__", "ext": ".parquet"},
    "CTLE_L4B": {"dir": "data/derived/layer5_ctle", "prefix": "results__", "ext": ".parquet"},
    "FINAL_RANKING_L5": {"dir": "data/derived/layer5", "prefix": "final_ranking__", "ext": ".parquet"},
    "LAYER2_8_EXTREMES": {"dir": "data/derived/layer2_8_extremes", "prefix": "extremes__", "ext": ".json"},
}

def get_latest_artifact_hash(root_dir: Path, key: str) -> str:
    config = ARTIFACT_MAP.get(key)
    if not config:
        return "MISSING"
    
    artifact_dir = root_dir / config["dir"]
    if not artifact_dir.exists():
        return "MISSING"
    
    # Pattern: {prefix}*{ext}
    pattern = f"{config['prefix']}*{config['ext']}"
    candidates = list(artifact_dir.glob(pattern))
    
    # Filter out .meta.json files if they accidentally matched (unlikely with .parquet/raw__ extension)
    candidates = [c for c in candidates if not c.name.endswith(".meta.json")]
    
    if not candidates:
        return "MISSING"
    
    # Sort by modification time to get the latest
    candidates.sort(key=lambda x: x.stat().st_mtime, reverse=True)
    latest = candidates[0]
    
    # Extract hash from filename (assuming content-addressable naming: {prefix}{hash}{ext})
    # Filename: raw__03b476e2005ea444d7099620e718a90b666176c1b9eb10375dbaa56de072738b.json
    name = latest.stem # raw__03b4...
    if "__" in name:
        return name.split("__")[-1]
    
    return "UNKNOWN_HASH"

def build_system_snapshot(root_dir: Path):
    """
    SIAP: System Integrity Attestation Snapshot Builder.
    Reads ALL production state from disk and anchors it to systemic identity.
    """
    gr_path = root_dir / "governance" / "governance_registry.json"
    if not gr_path.exists():
        raise FileNotFoundError("Governance Registry missing. Snapshot cannot be built.")
        
    with open(gr_path, "r", encoding="utf-8") as f:
        gr = json.load(f)
        
    ex_reg = gr.get("execution_registry", {})
    freeze_reg = gr.get("freeze_authority_registry", {})
    
    # 1. Collect Artifact Hashes from Disk (SIAP-STRICT)
    artifact_hash_map = {
        key: get_latest_artifact_hash(root_dir, key)
        for key in ARTIFACT_MAP.keys()
    }
    
    # 2. Precision Hashing for Execution Registry
    execution_registry_hash = compute_sha256(canonical_serialize(ex_reg))
    
    # 3. Environment Hash
    env_fingerprint = ex_reg.get("environment_fingerprint", {})
    environment_hash = compute_sha256(canonical_serialize(env_fingerprint))
    
    # 4. Freeze Timestamp (Dual Format)
    freeze_ms = freeze_reg.get("freeze_timestamp_ms", 0)
    freeze_iso = datetime.fromtimestamp(freeze_ms / 1000, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ") if freeze_ms else "PENDING"
    
    # 5. Construct Snapshot Object (Deterministic Field Ordering)
    # system_hash is computed last and appended.
    snapshot = {
        "constitution_version": gr.get("constitution_version_registry", "MISSING"),
        "pipeline_version": ex_reg.get("version", "PENDING"),
        "registry_hash": gr.get("registry_hash", "MISSING"),
        "environment_hash": environment_hash,
        "execution_registry_hash": execution_registry_hash,
        "freeze_timestamp": {
            "ms": freeze_ms,
            "iso": freeze_iso
        },
        "artifact_hash_map": artifact_hash_map,
        "snapshot_time": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "system_hash": ""
    }
    
    # 6. Final SystemHash Computation (Non-Recursive)
    # The payload for hashing is the canonical serialization of all fields above.
    system_hash = compute_sha256(canonical_serialize(snapshot))
    
    # Update the hash in the final object
    snapshot["system_hash"] = system_hash
    
    return snapshot, system_hash

def emit_snapshot(root_dir: Path):
    snapshot, system_hash = build_system_snapshot(root_dir)
    
    filename = f"siap_snapshot__{system_hash}.json"
    target_path = root_dir / "governance" / "snapshots" / filename
    
    os.makedirs(target_path.parent, exist_ok=True)
    
    # Check for same-name collision (Storage Enforcement Rule 0.6)
    if target_path.exists():
         with open(target_path, "r", encoding="utf-8") as f:
              existing = json.load(f)
              # Verify existing hash by removing system_hash field
              existing_payload = existing.copy()
              existing_payload.pop("system_hash", None)
              if compute_sha256(canonical_serialize(existing_payload)) != system_hash:
                   raise PermissionError("Snapshot Collision Violation. Identical filename has different SHA.")
    
    with open(target_path, "w", encoding="utf-8") as f:
        f.write(canonical_serialize(snapshot))
        
    return target_path, system_hash
