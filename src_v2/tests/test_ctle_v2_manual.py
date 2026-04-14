import pandas as pd
import numpy as np
import sys
from pathlib import Path

# Ensure project root is importable
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src_v2.layer4b.engine import run_ctle_panel

def test_ctle_logic():
    print("Testing CTLE v2 Logic...")
    
    # Mock Daily Data
    # 1. Bullish transition at T10
    # 2. Bullish reversed to Bearish at T30 (Failure if Weekly hasn't hit yet)
    # 3. New Bullish transition at T50
    # 4. Weekly Bullish at T70 (Matches T50)
    
    days_ms = 1000 * 60 * 60 * 24
    
    daily_data = [
        {"ts_ms": 0, "state": "LL", "symbol": "TEST"},
        {"ts_ms": 10*days_ms, "state": "HH", "symbol": "TEST"}, # Bullish Flip 1
        {"ts_ms": 20*days_ms, "state": "HH", "symbol": "TEST"},
        {"ts_ms": 30*days_ms, "state": "LL", "symbol": "TEST"}, # Bearish Flip (Failure of Flip 1)
        {"ts_ms": 40*days_ms, "state": "LL", "symbol": "TEST"},
        {"ts_ms": 50*days_ms, "state": "HH", "symbol": "TEST"}, # Bullish Flip 2
        {"ts_ms": 60*days_ms, "state": "HH", "symbol": "TEST"},
        {"ts_ms": 70*days_ms, "state": "HH", "symbol": "TEST"},
        {"ts_ms": 80*days_ms, "state": "HH", "symbol": "TEST"},
    ]
    
    weekly_data = [
        {"ts_ms": 0, "state": "LL", "symbol": "TEST"},
        {"ts_ms": 10*days_ms, "state": "LL", "symbol": "TEST"}, # Weekly check at T10
        {"ts_ms": 30*days_ms, "state": "LL", "symbol": "TEST"}, # Weekly check at T30
        {"ts_ms": 50*days_ms, "state": "LL", "symbol": "TEST"}, # Weekly check at T50
        {"ts_ms": 60*days_ms, "state": "LL", "symbol": "TEST"}, # Weekly check at T60
        {"ts_ms": 70*days_ms, "state": "HH", "symbol": "TEST"}, # Weekly match at T70
    ]
    
    df_d = pd.DataFrame(daily_data)
    df_w = pd.DataFrame(weekly_data)
    
    results = run_ctle_panel(df_d, df_w)
    
    print("\nResults Preview:")
    print(results[["date", "delta_t", "regime_phase", "event_timestamp"]])
    
    # Assertions for New Schema
    expected_cols = ["date", "symbol", "delta_t", "regime_phase", "event_timestamp", "event_age"]
    assert list(results.columns) == expected_cols
    
    # Verify No NaNs
    assert not results.isnull().values.any()
    
    # T10 to T29 should be EARLY (Flip 1)
    # T10 to T29 should be EARLY (Flip 1)
    # T30 to T49 should be EARLY (Flip 2) -- Wait, Flip 1 failed at T30. 
    # At T30, the newest valid event is T30 (Bearish).
    # Since there's no weekly bearish transition yet, T30 is EARLY.
    
    t10_row = results[results['event_timestamp'] == 10*days_ms]
    assert not t10_row.empty
    assert t10_row.iloc[0]['regime_phase'] == "EARLY"
    
    t30_row = results[results['event_timestamp'] == 30*days_ms]
    assert not t30_row.empty
    assert t30_row.iloc[0]['regime_phase'] == "EARLY"
    
    t70_row = results[results['date'] == pd.to_datetime(70*days_ms, unit='ms', utc=True).strftime("%Y-%m-%d")]
    assert t70_row.iloc[0]['regime_phase'] == "CONFIRMED"
    # delta_t at T70: t_w(70) - t_d(50) = 20 days
    assert t70_row.iloc[0]['delta_t'] == 20.0
    
    # Verify Delta-T at EARLY (T50)
    t50_row = results[results['date'] == pd.to_datetime(50*days_ms, unit='ms', utc=True).strftime("%Y-%m-%d")]
    # current_time(50) - t_d(50) = 0
    assert t50_row.iloc[0]['delta_t'] == 0.0
    
    # Verify Delta-T at EARLY (T60)
    t60_row = results[results['date'] == pd.to_datetime(60*days_ms, unit='ms', utc=True).strftime("%Y-%m-%d")]
    # current_time(60) - t_d(50) = 10 days
    assert t60_row.iloc[0]['delta_t'] == 10.0

    print("\nLogic Verification PASSED.")

if __name__ == "__main__":
    test_ctle_logic()
