"""
Layer 2.7 - Input Loader Discipline

Consumes STRUCTURAL_STATE_L2_6 contract.
Enforces strictly:
- Column validation
- float64 types (except state/date)
- Deterministic row ordering (monotonic date)
- No NaN
- No null structural_state
- Truncation at freeze_timestamp
- UTC normalisation
- No duplicate weekly bars
"""
import pandas as pd
import numpy as np

EXPECTED_COLUMNS = [
    "date",
    "open",
    "high",
    "low",
    "close",
    "structural_state",
    "swing_high_flag",
    "swing_low_flag"
]

FLOAT_COLUMNS = [
    "open",
    "high",
    "low",
    "close",
    "swing_high_flag",
    "swing_low_flag"
]

def load_structural_state(df: pd.DataFrame, freeze_timestamp: pd.Timestamp) -> pd.DataFrame:
    """
    Validates and loads structural state for Layer 2.7.
    """
    # 1. Column Validation
    missing = set(EXPECTED_COLUMNS) - set(df.columns)
    if missing:
        raise ValueError(f"Schema mismatch: missing columns {missing}")
    
    # Exact set of expected columns
    df = df[EXPECTED_COLUMNS].copy()
    
    # 2. Enforce UTC DateTime
    if not pd.api.types.is_datetime64_any_dtype(df["date"]):
        df["date"] = pd.to_datetime(df["date"], utc=True)
    
    if df["date"].dt.tz is None:
        raise ValueError("Schema mismatch: date column must be UTC timezone-aware.")
    
    if str(df["date"].dt.tz) != "UTC":
        df["date"] = df["date"].dt.tz_convert("UTC")
        
    # 3. Freeze Cut Truncation
    if freeze_timestamp.tzinfo is None:
        raise ValueError("freeze_timestamp must be tz-aware (UTC)")
    
    if str(freeze_timestamp.tzinfo) != "UTC":
        freeze_timestamp = freeze_timestamp.tz_convert("UTC")
        
    df = df[df["date"] <= freeze_timestamp].copy()
    
    # 4. Enforce Deterministic Monotonic Order
    if not df["date"].is_monotonic_increasing:
        raise ValueError("Schema mismatch: date index is not monotonically increasing.")
    
    # 5. Row Duplicate Check
    if df["date"].duplicated().any():
        raise ValueError("Schema mismatch: duplicate weekly bars detected.")
        
    # 6. Float64 Enforcement
    for col in FLOAT_COLUMNS:
        df[col] = df[col].astype(np.float64)
            
    # 7. No NaN Check
    if df[FLOAT_COLUMNS].isna().any().any():
        raise ValueError("Schema mismatch: NaN values detected in numeric columns.")
        
    # 8. No null structural_state Check
    if df["structural_state"].isna().any() or (df["structural_state"] == "").any():
        raise ValueError("Schema mismatch: null or empty structural_state detected.")

    # 9. Ensure row index is reset deterministically
    df.reset_index(drop=True, inplace=True)
    
    return df
