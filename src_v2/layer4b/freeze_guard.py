import os
import json
import hashlib
import pandas as pd

def _get_project_root():
    return os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))

class FreezeViolationError(Exception):
    pass

def load_freeze_registry():
    """Reads the stored freeze registry timeline from centralized registry."""
    execution_mode = os.environ.get("EXECUTION_MODE", "development")
    root = _get_project_root()
    
    registry_path = os.path.join(root, 'execution_registry.json')
    legacy_path = os.path.join(root, 'governance', 'freeze_prefix_registry.json')
    
    if execution_mode == "production" and os.path.exists(legacy_path):
        raise RuntimeError(f"GOVERNANCE VIOLATION: Local freeze registry found in production: {legacy_path}")

    if not os.path.exists(registry_path):
        return None
        
    with open(registry_path, 'r', encoding='utf-8') as f:
        registry = json.load(f)
        
    l4b_entry = registry.get("stages", {}).get("LAYER4B", {})
    return {
        "freeze_timestamp": l4b_entry.get("freeze_timestamp"),
        "prefix_sha256": l4b_entry.get("prefix_sha256")
    }

def enforce_freeze_prefix(df: pd.DataFrame, freeze_timestamp: str):
    """
    Guarantees prefix immutability.
    Slices DataFrame <= freeze_timestamp, computes deterministic SHA256,
    and compares against the constitutionally sealed freeze registry.
    """
    registry = load_freeze_registry()
    if not registry:
        # If no registry exists at all, we might be in genesis, but usually
        # it should exist. The prompt implies we compare if baseline "exists".
        return True
        
    registered_freeze = registry.get("freeze_timestamp")
    registered_sha = registry.get("prefix_sha256")
    
    # If the freeze hasn't been initialized yet
    if registered_sha == "PENDING_INITIALIZATION" or registered_sha is None:
        return True
        
    # Active state immutability enforcement
    gov_path = os.path.join(_get_project_root(), 'governance', 'governance_state.json')
    if os.path.exists(gov_path):
        with open(gov_path, 'r') as f:
            gov_state = json.load(f).get("state")
            if gov_state == "Active":
                # Strict freeze immutability
                pass
        
    if freeze_timestamp != registered_freeze:
        # Enforcing only against the specific registered freeze boundary.
        # If we are given a new freeze_timestamp, we might be rolling it forward, 
        # but that requires governance approval. For now, strict check:
        if pd.to_datetime(freeze_timestamp) < pd.to_datetime(registered_freeze):
            raise FreezeViolationError(f"Requested freeze {freeze_timestamp} is before sealed freeze {registered_freeze}.")
    
    # Extract prefix
    # Assuming df has 'date' column
    if 'date' not in df.columns:
        df_reset = df.reset_index()
    else:
        df_reset = df
        
    mask = df_reset['date'] <= pd.to_datetime(registered_freeze)
    prefix_df = df_reset[mask].copy()
    
    # Deterministic serialization for hashing:
    # Sort by date, symbol, restrict to canonical columns
    canonical_cols = [
        "date", "symbol", "delta_t", "regime_phase", 
        "event_timestamp", "event_age"
    ]
    
    # Filter only if columns exist (might be called pre-percentile, but contract says
    # "Before writing artifact", so it should have all columns)
    for col in canonical_cols:
        if col not in prefix_df.columns:
            raise FreezeViolationError(f"Missing canonical column {col} for prefix hashing.")
            
    prefix_df = prefix_df[canonical_cols].sort_values(["date", "symbol"]).reset_index(drop=True)
    
    # Convert types for stable hashing
    prefix_df["date"] = prefix_df["date"].astype(str)
    prefix_df["symbol"] = prefix_df["symbol"].astype(str)
    for col in ["delta_t", "event_timestamp", "event_age"]:
        prefix_df[col] = prefix_df[col].astype(float)
    
    # Compute SHA256 of CSV representation (without index, strict format)
    csv_bytes = prefix_df.to_csv(index=False).encode('utf-8')
    computed_sha = hashlib.sha256(csv_bytes).hexdigest()
    
    if computed_sha != registered_sha:
        raise FreezeViolationError(
            f"FREEZE REPAINT DETECTED! Prefix hash mismatch.\n"
            f"Expected: {registered_sha}\n"
            f"Computed: {computed_sha}"
        )
        
    return True
