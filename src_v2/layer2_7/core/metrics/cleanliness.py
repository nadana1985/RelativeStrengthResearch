"""
Layer 2.7 - cleanliness

Formal Surface Section: 6.2 (Continuation Cleanliness)
Accumulator Policy: REGIME_SCOPED
Baseline: 1.0

Enforces:
- Deterministic reduction order
- Uses only data <= t
- Explicit enforcement hooks
"""
from typing import Any
import pandas as pd

from src_v2.layer2_7.core.accumulator import RegimeScopedAccumulator
from src_v2.layer2_7.enforcement.freeze import validate_window_boundary, assert_no_forward_window

class CleanlinessMetric(RegimeScopedAccumulator):
    def __init__(self):
        super().__init__(baseline_value=1.0)
        
    def update(self, current_idx: int, df: pd.DataFrame) -> float:
        """
        Computes cleanliness score incrementally.
        """
        assert_no_forward_window(current_idx, current_idx)
        
        structural_state = df.at[current_idx, "structural_state"]
        
        is_reset = self.process_regime_boundary(structural_state)
        if is_reset:
            self.reset_state()
            
        if structural_state in ("NONE", ""):
            return 0.0
            
        # Minimal structural logic placeholder
        open_price = float(df.at[current_idx, "open"])
        close_price = float(df.at[current_idx, "close"])
        
        is_counter_trend = False
        if structural_state == "BULL_REGIME" and close_price < open_price:
            is_counter_trend = True
        elif structural_state == "BEAR_REGIME" and close_price > open_price:
            is_counter_trend = True
            
        if not self._is_initialized:
            self._is_initialized = True
            
        if is_counter_trend:
            self._current_value = max(0.0, self._current_value - 0.05)
            
        return self._current_value
