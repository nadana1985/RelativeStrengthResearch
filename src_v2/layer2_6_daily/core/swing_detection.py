import numpy as np

from .transition_matrix import SWING_WINDOW_N, ConstitutionalViolation

def detect_swings(highs: np.ndarray, lows: np.ndarray):
    if not isinstance(highs, np.ndarray) or not isinstance(lows, np.ndarray):
        raise ConstitutionalViolation("Inputs must be numpy arrays")
    
    if highs.ndim != 1 or lows.ndim != 1:
        raise ConstitutionalViolation("Inputs must be 1D arrays")

    n = len(highs)
    if len(lows) != n:
        raise ConstitutionalViolation("Length mismatch between highs and lows")
    
    swing_high_flags = np.zeros(n, dtype=np.int8)
    swing_low_flags = np.zeros(n, dtype=np.int8)
    
    for i in range(n):
        if i < 2 * SWING_WINDOW_N:
            continue
            
        center_idx = i - SWING_WINDOW_N
        
        # Skip if center point is NaN (cannot be a swing)
        if np.isnan(highs[center_idx]) or np.isnan(lows[center_idx]):
            continue

        high_window = highs[i - 2 * SWING_WINDOW_N : i + 1]
        low_window = lows[i - 2 * SWING_WINDOW_N : i + 1]
        
        # np.nanmax/min will ignore NaNs in the window
        # A swing is valid even if some neighboring bars are NaN, 
        # as long as the center bar is the extreme of the non-NaN bars.
        max_val = np.nanmax(high_window)
        min_val = np.nanmin(low_window)
        
        if highs[center_idx] == max_val:
            # argmax returns the first index of the maximum value
            if np.nanargmax(high_window) == SWING_WINDOW_N:
                swing_high_flags[i] = 1
                
        if lows[center_idx] == min_val:
            if np.nanargmin(low_window) == SWING_WINDOW_N:
                swing_low_flags[i] = 1
                
    return swing_high_flags, swing_low_flags
