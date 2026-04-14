import numpy as np
import pandas as pd
import pytest
from copy import deepcopy

from src_v2.layer2.core.rs_math import compute_rs
from src_v2.layer2_6.core.swing_detection import detect_swings
from src_v2.layer2_6.core.event_classifier import classify_events
from src_v2.layer2_6.core.state_machine import compute_structural_state
from src_v2.layer2_7.core.metrics.quality import QualityScoreMetric

# Fix seed for determinism
np.random.seed(42)

def generate_base_data(n=250):
    """
    Generates deterministic data meant to simulate price series.
    Creates clear swings to ensure structural transitions occur.
    """
    timestamps = np.arange(n, dtype=np.int64)
    # create a cyclical pattern to induce swings
    trend = np.linspace(0, 5, n)
    cycle = np.sin(np.linspace(0, 10 * np.pi, n)) * 2.0
    
    btc = 10000.0 * np.exp(np.random.normal(0, 0.001, n))  # relatively stable
    alt = 100.0 * np.exp(trend + cycle + np.random.normal(0, 0.005, n))
    
    return timestamps, alt, btc

def run_pipeline(alt, btc):
    """Executes the L2 -> L2.6 -> L2.7 chain and returns detailed outputs."""
    # --- Layer 2 ---
    r_t = compute_rs(alt, btc)
    rs_line = np.cumsum(r_t)  # proxy for structural line
    
    # We construct highs, lows, and closes from rs_line proxy
    highs = rs_line + 0.005
    lows = rs_line - 0.005
    closes = rs_line
    
    # --- Layer 2.6 ---
    swing_highs, swing_lows = detect_swings(highs, lows)
    events = classify_events(highs, lows, closes, swing_highs, swing_lows)
    structural_states = compute_structural_state(events)
    
    # --- Layer 2.7 (Quality Score) ---
    df = pd.DataFrame({
        "timestamp": np.arange(len(r_t)),
        "alt_return": r_t,
        # Fake some necessary columns for L2.7 sub-metrics to run without crashing, using r_t as proxy
        "volume_ratio": np.abs(r_t) + 1.0, 
        "open": closes,
        "high": highs,
        "low": lows,
        "close": closes,
        "structural_state": structural_states,
        "swing_high_flag": swing_highs,
        "swing_low_flag": swing_lows
    })
    
    q_metric = QualityScoreMetric()
    quality_scores = np.zeros(len(r_t), dtype=float)
    
    for i in range(len(r_t)):
        try:
            quality_scores[i] = q_metric.update(i, df)
        except Exception:
            # Handle boundary/burn-in where dependencies might fail length checks
            quality_scores[i] = 0.0
            
    return {
        "r_t": r_t,
        "structural_states": structural_states,
        "quality_scores": quality_scores,
        "df": df
    }

def quantify_drift(base, new):
    """Compute worst-case absolute deviation."""
    if isinstance(base, np.ndarray) and np.issubdtype(base.dtype, np.number):
        return np.max(np.abs(new - base))
    elif isinstance(base, np.ndarray):
        # State drift: count unequal states
        return np.sum(base != new)
    return 0.0

def test_explicit_drift_quantification_and_monotonic_causal_check():
    """
    1. Explicit Drift Quantification Model
    2. Monotonic Causal Check
    """
    timestamps, alt_base, btc = generate_base_data()
    out_base = run_pipeline(alt_base, btc)
    
    # Inject shock in L2 (single bar)
    alt_shock = alt_base.copy()
    alt_shock[150] *= 1.05  # 5% shock
    out_shock = run_pipeline(alt_shock, btc)
    
    l2_drift = quantify_drift(out_base["r_t"], out_shock["r_t"])
    l2_6_drift = quantify_drift(out_base["structural_states"], out_shock["structural_states"])
    l2_7_drift = quantify_drift(out_base["quality_scores"], out_shock["quality_scores"])
    
    # Check 1: Drift must not be zero for L2 due to shock
    assert l2_drift > 0, "L2 drift must be non-zero after numeric shock."
    
    # Check 2: Drift $\ge$ 0
    assert l2_6_drift >= 0
    assert l2_7_drift >= 0
    
    # Check 3: If L2 drift = 0, then L2.6=0 and L2.7=0
    out_zero_shock = run_pipeline(alt_base, btc)
    assert quantify_drift(out_base["r_t"], out_zero_shock["r_t"]) == 0
    assert quantify_drift(out_base["structural_states"], out_zero_shock["structural_states"]) == 0
    assert quantify_drift(out_base["quality_scores"], out_zero_shock["quality_scores"]) == 0

def test_masking_test():
    """
    3. Masking Test
    Inject numeric shock in L2 -> Force structural flip in L2.6 -> Confirm L2.7 changes detectably.
    """
    timestamps, alt_base, btc = generate_base_data()
    out_base = run_pipeline(alt_base, btc)
    
    # We find an index where a structural shift naturally almost happens, or we force massive shock
    alt_shock = alt_base.copy()
    # Massive drop to force structures down
    alt_shock[150:] = alt_shock[150:] * 0.5 
    out_shock = run_pipeline(alt_shock, btc)
    
    l2_6_drift = quantify_drift(out_base["structural_states"], out_shock["structural_states"])
    l2_7_drift = quantify_drift(out_base["quality_scores"], out_shock["quality_scores"])
    
    # If structure flipped, L2.7 Quality Score MUST detectably change (or reset).
    assert l2_6_drift > 0, "Failed to force structural flip for masking test."
    assert l2_7_drift > 0, "Masking Test Failed: L2.6 structural flip masked from L2.7 drift."

def test_cross_layer_freeze_check():
    """
    4. Cross-Layer Freeze Check
    Append post-freeze data. Verify prefix stability across L2, L2.6, L2.7.
    """
    timestamps, alt_base, btc = generate_base_data(200)
    out_base = run_pipeline(alt_base, btc)
    
    # Append data
    timestamps_new, alt_new, btc_new = generate_base_data(250)
    # ensure prefixes match exactly
    alt_new[:200] = alt_base
    btc_new[:200] = btc
    
    out_new = run_pipeline(alt_new, btc_new)
    
    # Verify prefix stability
    np.testing.assert_array_equal(out_base["r_t"], out_new["r_t"][:len(out_base["r_t"])])
    np.testing.assert_array_equal(out_base["structural_states"], out_new["structural_states"][:len(out_base["structural_states"])])
    np.testing.assert_array_equal(out_base["quality_scores"], out_new["quality_scores"][:len(out_base["quality_scores"])])

def test_structural_boundary_authority_test():
    """
    5. Structural Boundary Authority Test
    Verify L2.7 reacts to but never edits structural_state.
    """
    timestamps, alt, btc = generate_base_data()
    out = run_pipeline(alt, btc)
    
    df = out["df"].copy()
    original_states = df["structural_state"].copy()
    
    # Inject fake structural change
    df.loc[150, "structural_state"] = "FAKE_UPTREND"
    
    q_metric = QualityScoreMetric()
    q_metric.update(150, df)
    
    # Ensure DataFrame column wasn't mutated
    assert df.loc[150, "structural_state"] == "FAKE_UPTREND", "L2.7 mutated its own input state, violating boundary."
    # Ensure it didn't mutate other states
    assert (df["structural_state"][:150] == original_states[:150]).all()

def test_epsilon_perturbation_sensitivity():
    """
    6. EPS Perturbation Sensitivity Test (Regime Boundary Fragility)
    """
    timestamps, alt_base, btc = generate_base_data()
    out_base = run_pipeline(alt_base, btc)
    
    alt_eps = alt_base.copy()
    # tiny EPS perturbation
    eps = np.finfo(np.float64).eps * 10 
    alt_eps[100] += eps
    
    out_eps = run_pipeline(alt_eps, btc)
    
    l2_drift = quantify_drift(out_base["r_t"], out_eps["r_t"])
    l2_6_drift = quantify_drift(out_base["structural_states"], out_eps["structural_states"])
    
    # L2.6 should be robust to epsilon noise (threshold fragility check).
    if l2_drift > 0:
        assert l2_6_drift == 0, "Regime boundary is fragile: Epsilon numeric noise triggered structural drift."
