"""
RUNTIME: Freeze Guard Module

Responsibilities per L2_BOUNDARY_SPEC_v1.0:
- Freeze truncation
- Read governance registry and freeze timestamp
- Enforce canonical time index before core invocation

Constraints:
- Freeze timestamp must originate from Governance Registry.
- Freeze cutoff must be passed as deterministic index bound.
"""

import numpy as np

from src_v2.layer2.enforcement.exceptions import ConstitutionalViolation

def apply_freeze(
    timestamps: np.ndarray,
    alt: np.ndarray,
    btc: np.ndarray,
    freeze_timestamp: int
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    
    # 1. Input Validation
    if not isinstance(timestamps, np.ndarray) or not isinstance(alt, np.ndarray) or not isinstance(btc, np.ndarray):
        raise ConstitutionalViolation("Inputs must be strictly numpy arrays.")
    
    if timestamps.dtype != np.int64:
        raise ConstitutionalViolation("timestamps must be np.int64 dtype.")
        
    if alt.dtype != np.float64 or btc.dtype != np.float64:
        raise ConstitutionalViolation("alt and btc must be np.float64 dtype.")
        
    n = len(timestamps)
    if len(alt) != n or len(btc) != n:
        raise ConstitutionalViolation("All arrays must have identical length.")
        
    if n < 2:
        raise ConstitutionalViolation("Array length must be >= 2.")
        
    # 2. Ascending Order Enforcement
    if (timestamps[1:] <= timestamps[:-1]).any():
        raise ConstitutionalViolation("timestamps must be strictly monotonically increasing.")
        
    # 3. Exact Freeze Match
    matches = np.where(timestamps == freeze_timestamp)[0]
    if len(matches) == 0:
        raise ConstitutionalViolation("Freeze timestamp not found in series.")
        
    if len(matches) > 1:
        raise ConstitutionalViolation("Duplicate freeze timestamp found in series.")
        
    # 4. Freeze Index Determination
    freeze_index = int(matches[0])
    
    # 5. No Value Mutation and Returning Truncated
    # Array slicing creates a view, no mutation/reshaping done directly on elements.
    truncated_timestamps = timestamps[:freeze_index + 1]
    truncated_alt = alt[:freeze_index + 1]
    truncated_btc = btc[:freeze_index + 1]
    
    return truncated_timestamps, truncated_alt, truncated_btc
