"""
Layer 2.7 - Enforcement Layer

Validation functions:
- assert_no_nan()
- assert_no_cross_asset()
- assert_prefix_stability()
- assert_accumulator_policy_declared()
- assert_regime_boundary_reset()
- assert_first_bar_initialization_rule()

Enforcement must fail hard (Tier 2 Halt).
"""
import pandas as pd
from typing import Any
from src_v2.layer2_7.core.accumulator import AccumulatorPolicy, RegimeScopedAccumulator
from src_v2.layer2_7.enforcement.freeze import assert_prefix_stability

def assert_no_nan(df: pd.DataFrame) -> None:
    """Enforces no NaN in the final metric dataframe."""
    if df.isna().any().any():
        raise ValueError("Tier 2 Halt: NaN detected in L2.7 metrics.")

def assert_no_cross_asset(expected_asset_id: str, current_asset_id: str) -> None:
    """
    Ensures that the input dataset contains only a single asset being processed.
    """
    if expected_asset_id != current_asset_id:
        raise ValueError("Tier 2 Halt: Cross-asset contamination detected.")

def assert_accumulator_policy_declared(metric: Any) -> None:
    """Ensures the metric inherits from AccumulatorPolicy explicitly."""
    if not isinstance(metric, AccumulatorPolicy):
        raise ValueError(
            f"Tier 2 Halt: Metric {type(metric).__name__} does not declare AccumulatorPolicy."
        )

def assert_regime_boundary_reset(metric: Any) -> None:
    """
    Ensures that, if REGIME_SCOPED, the metric handles boundary resets.
    """
    if isinstance(metric, RegimeScopedAccumulator):
        if not hasattr(metric, 'process_regime_boundary') or not callable(metric.process_regime_boundary):
            raise ValueError("Tier 2 Halt: Regime boundary reset hook not implemented correctly on RegimeScopedAccumulator.")

def assert_first_bar_initialization_rule(metric: AccumulatorPolicy) -> None:
    """
    Enforces Metric Invariants §3.2 baseline declaration.
    Ensures that initialize is deterministic and baseline is explicit.
    """
    try:
        baseline = metric.declare_initialization_baseline()
        if not isinstance(baseline, float):
            raise ValueError("Tier 2 Halt: Baseline must be float64.")
    except Exception as e:
        raise ValueError(f"Tier 2 Halt: Metric failed baseline declaration. {str(e)}")
