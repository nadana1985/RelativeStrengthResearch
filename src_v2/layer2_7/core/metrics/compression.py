"""
Layer 2.7 - compression_score

Formal Surface Section: 3.2 (Regime Strength / Structural Range Expansion) / Quality Scoring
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

class CompressionScoreMetric(RegimeScopedAccumulator):
    def __init__(self):
        super().__init__(baseline_value=0.0)
        
    def update(self, current_idx: int, df: pd.DataFrame) -> float:
        """
        Computes compression score for current index t.
        """
        assert_no_forward_window(current_idx, current_idx)
        
        structural_state = df.at[current_idx, "structural_state"]
        
        is_reset = self.process_regime_boundary(structural_state)
        if is_reset:
            self.reset_state()
            
        if structural_state in ("NONE", ""):
            return 0.0
            
        # Minimal structural logic pending explicit formula
        high = float(df.at[current_idx, "high"])
        low = float(df.at[current_idx, "low"])
        current_range = high - low
        
        if not self._is_initialized:
            self._state['init_range'] = current_range
            self._is_initialized = True
            
        if current_range == 0.0:
            self._current_value = 0.0
        else:
            # Deterministic reduction logic
            score = self._state['init_range'] / current_range
            # Bounding the score deterministically
            self._current_value = max(0.0, min(1.0, float(score)))
            
        return self._current_value
