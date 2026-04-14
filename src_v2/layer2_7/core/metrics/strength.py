"""
Layer 2.7 - strength_score

Formal Surface Section: 3.2 (Regime Strength)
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

class StrengthScoreMetric(RegimeScopedAccumulator):
    def __init__(self):
        super().__init__(baseline_value=0.0)
        
    def update(self, current_idx: int, df: pd.DataFrame) -> float:
        """
        Computes strength score for current index t.
        """
        assert_no_forward_window(current_idx, current_idx)
        
        structural_state = df.at[current_idx, "structural_state"]
        
        is_reset = self.process_regime_boundary(structural_state)
        if is_reset:
            self.reset_state()
            
        if structural_state in ("NONE", ""):
            return 0.0
            
        # Minimal structural logic placeholder
        close_price = float(df.at[current_idx, "close"])
        
        if not self._is_initialized:
            self._state['init_close'] = close_price
            self._state['run_length'] = 0.0
            self._is_initialized = True
            
        self._state['run_length'] += 1.0
        
        # Deterministic accumulation logic (e.g. cumulative directional momentum)
        diff = close_price - self._state['init_close']
        
        if structural_state == "BULL_REGIME":
            strength = diff / self._state['run_length'] if self._state['run_length'] > 0 else 0.0
        elif structural_state == "BEAR_REGIME":
            strength = -diff / self._state['run_length'] if self._state['run_length'] > 0 else 0.0
        else:
            strength = 0.0
            
        # Bound score deterministically [0, 1]
        self._current_value = max(0.0, min(1.0, float(strength) / 100.0))
            
        return self._current_value
