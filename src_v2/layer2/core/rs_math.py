"""
CORE: Pure Math Domain

Responsibilities per L2_BOUNDARY_SPEC_v1.0:
- Compute R_t = ALT_t / BTC_t
- Compute r_t = ln(R_t / R_{t-1})
- Operate only on float64 numpy arrays

Constraints:
- No file I/O
- No freeze logic
- No JSON serialization
- No registry access
- No environment inspection
- No logging

Exposes: compute_rs(alt: np.ndarray, btc: np.ndarray) -> np.ndarray
"""

import numpy as np

def compute_rs(alt_close: np.ndarray, btc_close: np.ndarray) -> np.ndarray:
    """
    Compute Relative Strength (RS) level as a simple ratio.
    RS_t = ALT_t / BTC_t
    """
    alt = np.asarray(alt_close, dtype=np.float64)
    btc = np.asarray(btc_close, dtype=np.float64)

    if alt.shape != btc.shape:
        raise ValueError("ALT and BTC length mismatch")

    if alt.size == 0:
        raise ValueError("Empty input series")

    # --- Safe division (no hard failure) ---
    with np.errstate(divide="ignore", invalid="ignore"):
        rs = alt / btc

    # --- Normalize invalid values WITHOUT changing shape ---
    rs = rs.astype(np.float64, copy=False)
    rs[~np.isfinite(rs)] = np.nan

    return rs

# Backward compatibility (if older code imports this)
compute_rs_series = compute_rs
