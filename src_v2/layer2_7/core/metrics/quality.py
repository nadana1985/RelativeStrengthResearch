"""
Layer 2.7 - quality_score

Formal Surface Section: 7.1 (Composition Law)
Accumulator Policy: REGIME_SCOPED
Baseline: 0.0

Enforces:
- Deterministic reduction order
- Uses only data <= t
- Explicit enforcement hooks
"""
from typing import Any
import pandas as pd
import numpy as np
import os
import json

from src_v2.layer2_7.core.accumulator import RegimeScopedAccumulator
from src_v2.layer2_7.enforcement.freeze import validate_window_boundary, assert_no_forward_window

from src_v2.layer2_7.core.metrics.compression import CompressionScoreMetric
from src_v2.layer2_7.core.metrics.strength import StrengthScoreMetric
from src_v2.layer2_7.core.metrics.exhaustion import ExhaustionScoreMetric
from src_v2.layer2_7.core.metrics.cleanliness import CleanlinessMetric

class QualityScoreMetric(RegimeScopedAccumulator):
    def __init__(self):
        super().__init__(baseline_value=0.0)
        # Ensure instances per asset by instantiating inside the init
        self.compression = CompressionScoreMetric()
        self.strength = StrengthScoreMetric()
        self.exhaustion = ExhaustionScoreMetric()
        self.cleanliness = CleanlinessMetric()
        
        # Load gamma strictly from governance registry
        registry_path = os.path.normpath(os.path.join(
            os.path.dirname(__file__), "..", "..", "..", "..", "docs", "governance", "layer2_7", "L2_7_SENSITIVITY_BOUND_REGISTRY_v1.1"
        ))
        with open(registry_path, "r", encoding="utf-8") as f:
            content = f.read()
            first_brace = content.find("{", content.find("FULL STRUCTURE"))
            last_brace = content.rfind("}")
            json_str = content[first_brace:last_brace+1]
            registry = json.loads(json_str)
            self.gamma = float(registry["governance_parameters"]["structural_injection_gamma"])
        
        
    def update(self, current_idx: int, df: pd.DataFrame) -> float:
        """
        Computes quality score for current index t.
        """
        assert_no_forward_window(current_idx, current_idx)
        
        structural_state = df.at[current_idx, "structural_state"]
        
        is_reset = self.process_regime_boundary(structural_state)
        if is_reset:
            self.reset_state()
            
        if structural_state in ("NONE", ""):
            return 0.0
            
        c_score = self.compression.update(current_idx, df)
        s_score = self.strength.update(current_idx, df)
        e_score = self.exhaustion.update(current_idx, df)
        cl_score = self.cleanliness.update(current_idx, df)
        
        if not self._is_initialized:
            self._is_initialized = True
        
        # Explicit Composition Law
        q_base = (0.3 * s_score) + (0.3 * cl_score) + (0.2 * c_score) - (0.2 * e_score)
        
        i_t = 1.0 if is_reset else 0.0
        quality = q_base + (self.gamma * i_t)
        
        self._current_value = max(0.0, min(1.0, float(quality)))
        return self._current_value

def compute_quality(df_weekly: pd.DataFrame, structural_states: list[str], events: list[str]) -> np.ndarray:
    """
    Numeric entry point for Layer 2.7.
    """
    import pandas as pd
    # Build internal dataframe for updates
    df = df_weekly.copy().reset_index(drop=True)
    df["structural_state"] = structural_states
    
    # Map L2.6 event classifications to binary swing flags for ExhaustionMetric
    df["swing_high_flag"] = [1.0 if e and ("HIGH" in e or "BREAK_UP" in e) else 0.0 for e in events]
    df["swing_low_flag"] = [1.0 if e and ("LOW" in e or "BREAK_DOWN" in e) else 0.0 for e in events]
    
    metric = QualityScoreMetric()
    scores = []
    for i in range(len(df)):
        score = metric.update(i, df)
        scores.append(score)
        
    return np.array(scores, dtype=np.float64)

