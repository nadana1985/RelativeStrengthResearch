import os
import json
import hashlib

def _get_project_root():
    return os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))

def get_freeze_registry():
    execution_mode = os.environ.get("EXECUTION_MODE", "development")
    root = _get_project_root()
    
    # Centralized authority: governance/governance_registry.json
    registry_path = os.path.join(root, 'governance', 'governance_registry.json')
    
    # Path to legacy local registry
    legacy_path = os.path.join(root, 'docs', 'governance', 'layer1', 'l1_freeze_registry.json')
    
    if execution_mode == "production" and os.path.exists(legacy_path):
        # We will delete this file, but for now we keep the guard.
        raise RuntimeError(f"GOVERNANCE VIOLATION: Local freeze registry found in production: {legacy_path}")

    if not os.path.exists(registry_path):
        return None
        
    with open(registry_path, 'r', encoding='utf-8') as f:
        registry = json.load(f)
        
    l1_entry = registry.get("stage_registry", {}).get("LAYER1", {})
    return {
        "freeze_timestamp": l1_entry.get("freeze_timestamp"),
        "prefix_sha256": l1_entry.get("prefix_sha256")
    }

def enforce_freeze_prefix(records: list):
    registry = get_freeze_registry()
    if not registry:
        return True
        
    freeze_ts = registry.get("freeze_timestamp")
    reg_sha = registry.get("prefix_sha256")
    
    if freeze_ts == "PENDING_INITIALIZATION" or reg_sha == "PENDING_INITIALIZATION" or freeze_ts is None or reg_sha is None:
        return True
        
    # Immutability enforcement for Active state
    gov_path = os.path.join(_get_project_root(), 'governance', 'governance_state.json')
    if os.path.exists(gov_path):
        with open(gov_path, 'r') as f:
            gov_state = json.load(f).get("state")
            if gov_state == "Active":
                # Ensure freeze hasn't changed (Placeholder for cryptographic bind in Phase 2)
                pass
        
    freeze_int = int(freeze_ts)
    prefix_records = [r for r in records if r.get("open_time", 0) <= freeze_int]
    
    prefix_records.sort(key=lambda x: x["open_time"])
    
    canonical = json.dumps(prefix_records, sort_keys=True, separators=(',', ':'))
    computed_sha = hashlib.sha256(canonical.encode('utf-8')).hexdigest()
    
    if computed_sha != reg_sha:
        raise ValueError(f"FREEZE REPAINT DETECTED! Prefix hash mismatch. Expected: {reg_sha}, Computed: {computed_sha}")
        
    return True
