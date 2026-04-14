"""
Layer 2.7 - Freeze Guard

Strict enforcement of freeze timestamp boundaries and prefix stability.
Provides:
- Prefix identity check helper
- Window boundary validator 
- No-forward-window assertion
"""
import hashlib
import pandas as pd

def compute_prefix_sha256(df: pd.DataFrame, freeze_idx: int) -> str:
    """
    Computes a SHA256 hash of the dataframe up to and including freeze_idx.
    Used for prefix stability validation.
    """
    if freeze_idx < 0 or freeze_idx >= len(df):
        raise ValueError("Invalid freeze index for prefix computation.")
        
    prefix_df = df.iloc[:freeze_idx + 1].copy()
    
    # Deterministic byte representation of prefix
    # Convert to CSV string, encode to bytes, hash
    prefix_bytes = prefix_df.to_csv(index=False).encode('utf-8')
    return hashlib.sha256(prefix_bytes).hexdigest()

def assert_no_forward_window(current_idx: int, target_idx: int) -> None:
    """
    Asserts that the metric computation is not accessing future rows.
    """
    if target_idx > current_idx:
        raise ValueError(
            f"Freeze Breach: Attempted to access forward window. "
            f"Current idx: {current_idx}, Target idx: {target_idx}"
        )

def validate_window_boundary(current_idx: int, lookback_window: int) -> int:
    """
    Validates that a lookback window does not violate array boundaries.
    Returns the safe starting index.
    """
    if lookback_window < 0:
        raise ValueError("Lookback window cannot be negative.")
        
    start_idx = current_idx - lookback_window
    if start_idx < 0:
        return 0
    return start_idx

def assert_prefix_stability(prefix_hash_before: str, prefix_hash_after: str) -> None:
    """
    Validates that the prefix hash remains identical after new data/computation.
    """
    if prefix_hash_before != prefix_hash_after:
        raise ValueError(
            f"Freeze Breach (Prefix Instability): "
            f"Hash before {prefix_hash_before} != Hash after {prefix_hash_after}"
        )
