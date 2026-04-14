import pytest
import pandas as pd
import numpy as np
import json
import os
from src_v2.layer2_7.tests.test_determinism import run_l2_7_pipeline
from src_v2.layer2_7.tests.test_metrics import generate_dummy_l2_6_data
from src_v2.layer2_7.tests.test_sensitivity import run_structural_perturbation_test

def build_dummy_df(states):
    n = len(states)
    df = pd.DataFrame({
        "date": pd.date_range("2020-01-01", periods=n, freq="W-MON", tz="UTC"),
        "structural_state": states,
        "close": np.full(n, 105.0),
        "high": np.full(n, 110.0),
        "low": np.full(n, 100.0),
        "open": np.full(n, 105.0),
        "weekly_slope": np.full(n, 0.01),
        "swing_high_flag": 0,
        "swing_low_flag": 0,
        "reference_high": 115,
        "reference_low": 95
    })
    return df

def test_single_regime_flip():
    states = ["ACCUMULATION"] * 10 + ["ACCELERATION_BULL"] * 5
    df = build_dummy_df(states)
    out = run_l2_7_pipeline(df)
    
    assert out["quality_score"].iloc[10] != out["quality_score"].iloc[9], "Quality score must change at regime flip!"

def test_no_regime_flip():
    states = ["ACCUMULATION"] * 15
    df = build_dummy_df(states)
    out = run_l2_7_pipeline(df)
    
    diffs = np.abs(np.diff(out["quality_score"].values))
    
    registry_path = os.path.normpath(os.path.join(
        os.path.dirname(__file__), "..", "..", "docs", "governance", "layer2_7", "L2_7_SENSITIVITY_BOUND_REGISTRY_v1.1"
    ))
    with open(registry_path, "r", encoding="utf-8") as f:
        content = f.read()
        json_str = content[content.find("FULL STRUCTURE"):]
        json_str = json_str[json_str.find("{") : json_str.rfind("}") + 1]
        registry = json.loads(json_str)
        gamma = float(registry["governance_parameters"]["structural_injection_gamma"])
    
    assert np.max(diffs) < gamma, "Phantom injection detected without flip!"

def test_rapid_regime_flip():
    states = ["ACCUMULATION", "ACCELERATION_BULL"] * 10
    df = build_dummy_df(states)
    out = run_l2_7_pipeline(df)
    
    assert out["quality_score"].between(0.0, 1.0).all(), "Quality score bounds breached during rapid flips!"

def test_long_regime():
    states = ["ACCELERATION_BEAR"] * 100
    df = build_dummy_df(states)
    out = run_l2_7_pipeline(df)
    
    assert out["quality_score"].between(0.0, 1.0).all(), "Quality score bounds breached in long regime!"

def test_amplification_ratio():
    df = generate_dummy_l2_6_data(100)
    drifts = run_structural_perturbation_test(df, 60, "ACCUMULATION")
    l27_drift = drifts["quality_score"]
    
    # Phase 6 Amplification ratio check
    # Amplification Ratio = L2.7 Drift / L2 Drift
    # L2 structural shift represents input magnitude 1.
    amp_ratio = l27_drift / 1.0
    
    assert np.isfinite(amp_ratio), "Amplification is infinite!"
    assert amp_ratio <= 10.0, f"Runaway amplification: {amp_ratio}"
    assert amp_ratio > 0.0, "Complete dampening to zero detected!"

def test_cross_layer_freeze():
    # Phase 7 — Cross-Layer Freeze Consistency
    states = ["ACCUMULATION"] * 20 + ["ACCELERATION_BULL"] * 80
    df_full = build_dummy_df(states)
    
    freeze_idx = 50
    df_prefix = df_full.iloc[:freeze_idx].copy()
    
    # Enforce Immutability Guard required by L2.6 Domain Contract
    for col in ["open", "high", "low", "close"]:
        df_full[col].values.flags.writeable = False
        df_prefix[col].values.flags.writeable = False
    
    # --- L2.6 Freeze Test ---
    from src_v2.layer2_6.core import run_layer2_6_pipeline
    st_full, ev_full, sh_full, sl_full = run_layer2_6_pipeline(
        df_full["open"].values, df_full["high"].values, df_full["low"].values, df_full["close"].values
    )
    st_prefix, ev_prefix, sh_prefix, sl_prefix = run_layer2_6_pipeline(
        df_prefix["open"].values, df_prefix["high"].values, df_prefix["low"].values, df_prefix["close"].values
    )
    
    # Wait, the confirmation lag N is 2. So the last 2 bars of the prefix might differ from the full run because the full run has future data to confirm them.
    # The pure freeze boundary applies to fully confirmed states.
    N = 2
    assert np.array_equal(st_full[:freeze_idx-N], st_prefix[:freeze_idx-N]), "L2.6 Structural State mutated retroactively!"
    
    # --- L2.7 Freeze Test ---
    out_full = run_l2_7_pipeline(df_full)
    out_prefix = run_l2_7_pipeline(df_prefix)
    
    metrics = ["compression_score", "exhaustion_score", "strength_score", "quality_score"]
    for m in metrics:
        assert np.allclose(out_full[m].values[:freeze_idx-N], out_prefix[m].values[:freeze_idx-N]), f"L2.7 {m} mutated retroactively!"

def test_determinism_matrix():
    # Phase 8 — Determinism Matrix (1, 4, 8 threads)
    # Re-use the existing resource determinism check from L2.7
    from src_v2.layer2_7.tests.test_resource_determinism import test_resource_determinism
    # If the system executes this without raising a ValueError, determinism across threads is mathematically preserved.
    test_resource_determinism()
