import json
import logging
import math
from datetime import datetime
from typing import Any
import numpy as np
import pandas as pd
from fastapi.responses import JSONResponse

logger = logging.getLogger("L6_SERIALIZATION")

def sanitize_nans(obj: Any) -> Any:
    """
    Robust systemic sanitizer: Collection-First Approach.
    Recursively replaces NaN, Inf, and NaT with None.
    Handles nested dicts, lists, numpy arrays, and pandas series.
    """
    # 1. Collection Handling (Handle first to prevent ambiguous truth values)
    if isinstance(obj, dict):
        return {k: sanitize_nans(v) for k, v in obj.items()}
    
    if isinstance(obj, (list, tuple)):
        return [sanitize_nans(v) for v in obj]
    
    if isinstance(obj, np.ndarray):
        return [sanitize_nans(v) for v in obj.tolist()]
    
    if isinstance(obj, pd.Series):
        return [sanitize_nans(v) for v in obj.tolist()]

    # 2. Scalar Handling
    if obj is None:
        return None
        
    # Standard Python float
    if isinstance(obj, float):
        if math.isnan(obj) or math.isinf(obj):
            return None
        return obj
    
    # Numpy Floating Types (e.g., np.float64)
    if isinstance(obj, np.floating):
        if np.isnan(obj) or np.isinf(obj):
            return None
        return float(obj)
    
    # Pandas/Numpy Timestamps and NaT
    if isinstance(obj, (pd.Timestamp, datetime, np.datetime64)):
        if pd.isna(obj):
            return None
        # ISO format is handled by the Encoder, but we can pass it as is
        return obj
    
    # Pandas NaT type specifically
    if obj is pd.NaT:
        return None

    # Handle remaining non-collection NaN cases from pandas/numpy
    try:
        if pd.isna(obj):
            return None
    except (ValueError, TypeError):
        # Already handled collections, so safe to proceed if check fails
        pass

    # 3. Passthrough (int, str, bool, etc.)
    return obj

class HighIntegrityJSONEncoder(json.JSONEncoder):
    """
    Standardized L6 JSON Encoder (Fallback Layer).
    - Also handles pd.Timestamp -> ISO 8601 UTC
    - np.integer -> int
    """
    def default(self, obj: Any) -> Any:
        # Datetime / Timestamp Handling (ISO 8601)
        if isinstance(obj, (datetime, pd.Timestamp)):
            return obj.isoformat()
        
        # Numpy integer casting
        if isinstance(obj, np.integer):
            return int(obj)
            
        # Numpy boolean casting
        if isinstance(obj, np.bool_):
            return bool(obj)

        if isinstance(obj, np.ndarray):
            return obj.tolist()

        return super().default(obj)

class SafeJSONResponse(JSONResponse):
    """
    FastAPI Response class with Recursive Sanitization.
    Enforces NaN -> null and ISO 8601 standards systemically.
    """
    def render(self, content: Any) -> bytes:
        # STEP 1: Deep Sanitization (Prevents NaN literals)
        sanitized = sanitize_nans(content)
        
        # STEP 2: Strict Encoding (allow_nan=False ensures no escapes)
        return json.dumps(
            sanitized,
            ensure_ascii=False,
            allow_nan=False, 
            indent=None,
            separators=(",", ":"),
            cls=HighIntegrityJSONEncoder
        ).encode("utf-8")
