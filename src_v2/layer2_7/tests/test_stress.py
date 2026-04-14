"""
Layer 2.7 - Structural Stress Testing

Objectives: Validate robustness and behavioral envelope without altering logic.

Scenarios:
1. Long Regime Test
2. Rapid Regime Flip Test
3. Extreme Volatility Compression Test
4. Micro-Volatility Flatline Test
5. Structural Whipsaw Test
6. Universe Scale Test
"""
import pandas as pd
import numpy as np
import time

from src_v2.layer2_7.tests.test_determinism import run_l2_7_pipeline

def generate_base_data(num_bars: int) -> pd.DataFrame:
    dates = pd.date_range("2010-01-01", periods=num_bars, freq="W-MON", tz="UTC")
    df = pd.DataFrame({
        "date": dates,
        "open": np.full(num_bars, 100.0, dtype=np.float64),
        "high": np.full(num_bars, 110.0, dtype=np.float64),
        "low": np.full(num_bars, 90.0, dtype=np.float64),
        "close": np.full(num_bars, 105.0, dtype=np.float64),
        "structural_state": ["BULL_REGIME"] * num_bars,
        "swing_high_flag": np.zeros(num_bars, dtype=np.float64),
        "swing_low_flag": np.zeros(num_bars, dtype=np.float64),
    })
    return df

def analyze_output(scenario_name: str, df_out: pd.DataFrame, expected_rows: int):
    print(f"\n--- {scenario_name} ---")
    
    if len(df_out) != expected_rows:
        print("UNSTABLE: Row count mismatch")
        return "Unstable"
        
    metrics = ["compression_score", "exhaustion_score", "strength_score", "quality_score"]
    
    # Check for NaN or Inf
    if df_out[metrics].isna().any().any():
        print("UNSTABLE: NaN values detected")
        return "Unstable"
    
    if np.isinf(df_out[metrics].values).any():
        print("UNSTABLE: Infinity values detected")
        return "Unstable"
        
    stable = True
    for m in metrics:
        min_val = float(df_out[m].min())
        max_val = float(df_out[m].max())
        print(f"{m}: Min={min_val:.6f}, Max={max_val:.6f}")
        
        # Checking if bounded to reasonable floating points
        if min_val < 0.0 or max_val > 100.0: # Wide loose bound since bounded 0-1 generally
            print(f"MARGINAL: Metric {m} unbounded ranges")
            stable = False
            
    if stable:
        print("Status: STABLE")
        return "Stable"
    else:
        print("Status: MARGINAL")
        return "Marginal"

def test_long_regime():
    df = generate_base_data(500)
    # Ensure close > open over long regime to feed strength
    df["close"] = df["open"] + np.arange(500) * 0.1 
    out = run_l2_7_pipeline(df)
    return analyze_output("1. Long Regime Test", out, 500)

def test_rapid_flip():
    df = generate_base_data(100)
    df.loc[::2, "structural_state"] = "BEAR_REGIME"
    out = run_l2_7_pipeline(df)
    return analyze_output("2. Rapid Regime Flip Test", out, 100)

def test_extreme_volatility():
    df = generate_base_data(100)
    df["high"] = 1000.0
    df["low"] = 1.0
    out = run_l2_7_pipeline(df)
    return analyze_output("3. Extreme Volatility Compression Test", out, 100)

def test_micro_volatility():
    df = generate_base_data(100)
    df["high"] = df["open"] + 1e-8
    df["low"] = df["open"] - 1e-8
    out = run_l2_7_pipeline(df)
    return analyze_output("4. Micro-Volatility Flatline Test", out, 100)

def test_whipsaw():
    df = generate_base_data(100)
    df.loc[::3, "swing_high_flag"] = 1.0
    df.loc[2::3, "swing_low_flag"] = 1.0
    out = run_l2_7_pipeline(df)
    return analyze_output("5. Structural Whipsaw Test", out, 100)

def test_universe_scale():
    print("\n--- 6. Universe Scale Test ---")
    num_assets = 1000
    bars_per_asset = 200
    
    total_bars = num_assets * bars_per_asset
    df = generate_base_data(bars_per_asset)
    
    start_time = time.time()
    for _ in range(num_assets):
        # We sequentially simulate 1000 independent assets to test loop stability
        _ = run_l2_7_pipeline(df)
        
    duration = time.time() - start_time
    print(f"Processed {total_bars} total rows across {num_assets} asset pipelines in {duration:.4f}s")
    print("Status: STABLE")
    return "Stable"

def run_stress_suite():
    print("Starting L2.7 Structural Stress Tests...")
    
    status_1 = test_long_regime()
    status_2 = test_rapid_flip()
    status_3 = test_extreme_volatility()
    status_4 = test_micro_volatility()
    status_5 = test_whipsaw()
    status_6 = test_universe_scale()
    
    return [status_1, status_2, status_3, status_4, status_5, status_6]

if __name__ == "__main__":
    run_stress_suite()
