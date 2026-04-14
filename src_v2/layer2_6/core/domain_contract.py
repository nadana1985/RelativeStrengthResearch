import numpy as np
from src_v2.layer2_6.core.transition_matrix import ConstitutionalViolation, SWING_WINDOW_N

"""
DOMAIN CONSTRAINT — RS ONLY

Input series MUST represent Relative Strength (RS) levels:

```
R_t = ALTUSDT_t / BTCUSDT_t
```

Using raw ALTUSDT price or returns is INVALID.

OHLC DOMAIN INTERPRETATION RULE

All OHLC values MUST be derived from RS time series.
RS levels assume a dimensionless ratio domain ($R_t = ALT/BTC$).
The primary structural input is the RS series ($R_t$); OHLC is auxiliary for fractal window extremes.

TEMPORAL RESOLUTION RULE:
- L2.6 operates at internal weekly resolution (UTC-aligned) for structural stability.
- This resolution is declared and consistent across all runs.

NaN-NEUTRALITY CONTRACT:
- NaN values MAY exist in input and MUST be preserved.
- NaN windows MUST be classified as `UNDEFINED`, and the structural state MUST be retained from the previous step (identity transition).
"""

def validate_ohlc_contract(open_arr: np.ndarray, high_arr: np.ndarray, low_arr: np.ndarray, close_arr: np.ndarray):
    arrays = {'open': open_arr, 'high': high_arr, 'low': low_arr, 'close': close_arr}
    
    # 4) Shape Consistency
    lengths = {len(arr) for arr in arrays.values()}
    if len(lengths) != 1:
        raise ConstitutionalViolation(f"Shape Consistency Violation: lengths differ {lengths}")
        
    length = lengths.pop()
    if length < (SWING_WINDOW_N * 2 + 1):
        raise ConstitutionalViolation("Insufficient bars for structural evaluation")

    # We enforce rules on all arrays
    for name, arr in arrays.items():
        # 1) Dtype Enforcement
        if not isinstance(arr, np.ndarray):
            raise ConstitutionalViolation(f"Invalid memory layout: {name} is not a numpy array")
        if type(arr) is not np.ndarray: # Strictly reject subclasses
            raise ConstitutionalViolation(f"Invalid memory layout: {name} is a subclassed array")
            
        if arr.dtype != np.float64:
            raise ConstitutionalViolation(f"Invalid dtype: {name} is not np.float64, found {arr.dtype}")
            
        if not arr.flags['C_CONTIGUOUS']:
            raise ConstitutionalViolation(f"Invalid memory layout: {name} is not C-contiguous")
            
        if arr.ndim != 1:
            raise ConstitutionalViolation(f"Invalid shape: {name} ndim={arr.ndim}, expected 1")
            
        # 5) Immutability Guard
        if arr.flags['WRITEABLE']:
            raise ConstitutionalViolation(f"Immutability Guard Violation: {name} is writable")

    # 2) Finite Value Enforcement (Infinity still forbidden, but NaN allowed per RS contract)
    for name, arr in arrays.items():
        if np.isinf(arr).any():
            raise ConstitutionalViolation(f"Non-finite values detected: {name} contains infinity")
