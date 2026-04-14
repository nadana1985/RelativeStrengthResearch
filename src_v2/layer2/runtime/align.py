"""
RUNTIME: Alignment Module

Responsibilities per L2_BOUNDARY_SPEC_v1.0:
- Timestamp alignment
- BTC alignment enforcement
- Index normalization

Constraints:
- Pass pre-truncated aligned arrays to core
- Never embed math logic
- Never alter rs results post-core except for deterministic validation
"""

import numpy as np

from src_v2.layer2.enforcement.exceptions import ConstitutionalViolation

def align_series(
    alt_series: list[tuple[int, float]],
    btc_series: list[tuple[int, float]]
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    
    if type(alt_series) is not list or type(btc_series) is not list:
        raise ConstitutionalViolation("Input series must be strictly of type list.")
        
    if len(alt_series) == 0 or len(btc_series) == 0:
        raise ConstitutionalViolation("Input series cannot be empty.")
        
    alt_dict = {}
    for item in alt_series:
        if type(item) is not tuple or len(item) != 2:
            raise ConstitutionalViolation("Each element must exactly be a tuple of length 2.")
            
        t, p = item
        if type(t) is not int:
            raise ConstitutionalViolation("Timestamp must be strictly int.")
        if type(p) is not float:
            raise ConstitutionalViolation("Price must be strictly float.")
            
        if np.isnan(p) or np.isinf(p):
            raise ConstitutionalViolation("Price cannot be NaN or Infinity.")
            
        if p <= 0.0:
            raise ConstitutionalViolation("Price must be strictly positive.")
            
        if t in alt_dict:
            raise ConstitutionalViolation("Duplicate offset timestamp detected in alt_series.")
            
        alt_dict[t] = p

    btc_dict = {}
    for item in btc_series:
        if type(item) is not tuple or len(item) != 2:
            raise ConstitutionalViolation("Each element must exactly be a tuple of length 2.")
            
        t, p = item
        if type(t) is not int:
            raise ConstitutionalViolation("Timestamp must be strictly int.")
        if type(p) is not float:
            raise ConstitutionalViolation("Price must be strictly float.")
            
        if np.isnan(p) or np.isinf(p):
            raise ConstitutionalViolation("Price cannot be NaN or Infinity.")
            
        if p <= 0.0:
            raise ConstitutionalViolation("Price must be strictly positive.")
            
        if t in btc_dict:
            raise ConstitutionalViolation("Duplicate offset timestamp detected in btc_series.")
            
        btc_dict[t] = p

    # 4. Strict INNER JOIN
    intersection = set(alt_dict.keys()).intersection(btc_dict.keys())
    if len(intersection) < 2:
        raise ConstitutionalViolation("Inner join of timestamps resulted in less than 2 aligned elements.")

    # 5. Canonical Ordering
    sorted_times = sorted(list(intersection))
    
    # 3. Monotonicity Enforcement
    for i in range(1, len(sorted_times)):
        if sorted_times[i] <= sorted_times[i-1]:
            raise ConstitutionalViolation("Aligned timestamps are not strictly monotonically increasing.")

    # 6. Price Extraction
    alt_aligned = [alt_dict[t] for t in sorted_times]
    btc_aligned = [btc_dict[t] for t in sorted_times]
    
    timestamps_array = np.array(sorted_times, dtype=np.int64)
    alt_array = np.array(alt_aligned, dtype=np.float64)
    btc_array = np.array(btc_aligned, dtype=np.float64)
    
    return timestamps_array, alt_array, btc_array
