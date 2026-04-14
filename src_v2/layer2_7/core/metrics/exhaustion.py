"""
Layer 2.7 - exhaustion_score

Formal Surface Section: 4.2 (Formal Exhaustion Surface)
Accumulator Policy: REGIME_SCOPED
Baseline: 0.0

Enforces:
- Deterministic reduction order
- Uses only data <= t
- Explicit enforcement hooks
"""
from typing import Any
import pandas as pd

from src_v2.layer2_7.core.accumulator import RegimeScopedAccumulator
from src_v2.layer2_7.enforcement.freeze import validate_window_boundary, assert_no_forward_window

class ExhaustionScoreMetric(RegimeScopedAccumulator):
    def __init__(self):
        super().__init__(baseline_value=0.0)
        
    def update(self, current_idx: int, df: pd.DataFrame) -> float:
        """
        Computes exhaustion score for current index t.
        """
        assert_no_forward_window(current_idx, current_idx)
        
        structural_state = df.at[current_idx, "structural_state"]
        
        is_reset = self.process_regime_boundary(structural_state)
        if is_reset:
            self.reset_state()
            
        if structural_state in ("NONE", ""):
            return 0.0
            
        # Minimal structural logic pending explicit formula
        swing_high = float(df.at[current_idx, "swing_high_flag"])
        swing_low = float(df.at[current_idx, "swing_low_flag"])
        
        if not self._is_initialized:
            self._state['bars_since_swing'] = 0.0
            self._is_initialized = True
            
        if swing_high == 1.0 or swing_low == 1.0:
            self._state['bars_since_swing'] = 0.0
        else:
            self._state['bars_since_swing'] += 1.0
            
        # Deterministic accumulation (distance from last swing)
        exhaustion = self._state['bars_since_swing'] / 10.0
        
        self._current_value = max(0.0, min(1.0, float(exhaustion)))
        return self._current_value
