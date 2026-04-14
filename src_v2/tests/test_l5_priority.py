import pandas as pd
import numpy as np
import sys
from pathlib import Path

# Ensure project root is importable
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src_v2.layer5.core.composite_engine import CompositeEngine

def test_l5_prioritization():
    print("Testing L5 Prioritization (CTLE v2)...")
    
    date = "2026-03-27"
    
    # Mock L2.7 Quality
    l2_7_data = [
        {"date": date, "symbol": "A", "quality_score": 0.9},
        {"date": date, "symbol": "B", "quality_score": 0.9},
        {"date": date, "symbol": "C", "quality_score": 0.9},
        {"date": date, "symbol": "D", "quality_score": 0.9},
        {"date": date, "symbol": "FAIL", "quality_score": 0.9},
        {"date": date, "symbol": "LOWQ", "quality_score": 0.4},
    ]
    
    # Mock L2.6 Structure
    l2_6_data = [
        {"date": date, "symbol": "A", "structural_state": "HH"},
        {"date": date, "symbol": "B", "structural_state": "HH"},
        {"date": date, "symbol": "C", "structural_state": "HH"},
        {"date": date, "symbol": "D", "structural_state": "HH"},
        {"date": date, "symbol": "FAIL", "structural_state": "HH"},
        {"date": date, "symbol": "LOWQ", "structural_state": "HH"},
    ]
    
    # Mock L4B CTLE v2
    # A: EARLY, delta_t=10
    # B: CONFIRMED, delta_t=20
    # C: CONFIRMED, delta_t=10
    # D: LATE, delta_t=5
    # FAIL: FAILED
    l4b_data = [
        {"date": date, "symbol": "A", "delta_t": 10.0, "regime_phase": "EARLY", "event_timestamp": 1000, "event_age": 10.0},
        {"date": date, "symbol": "B", "delta_t": 20.0, "regime_phase": "CONFIRMED", "event_timestamp": 2000, "event_age": 20.0},
        {"date": date, "symbol": "C", "delta_t": 10.0, "regime_phase": "CONFIRMED", "event_timestamp": 3000, "event_age": 30.0},
        {"date": date, "symbol": "D", "delta_t": 5.0, "regime_phase": "LATE", "event_timestamp": 4000, "event_age": 5.0},
        {"date": date, "symbol": "FAIL", "delta_t": 0.0, "regime_phase": "FAILED", "event_timestamp": 5000, "event_age": 0.0},
        {"date": date, "symbol": "LOWQ", "delta_t": 10.0, "regime_phase": "EARLY", "event_timestamp": 1000, "event_age": 10.0},
    ]
    
    df_l27 = pd.DataFrame(l2_7_data)
    df_l26 = pd.DataFrame(l2_6_data)
    df_l4b = pd.DataFrame(l4b_data)
    
    # Run L5
    results = CompositeEngine.run(df_l27, df_l4b, df_l26)
    
    print("\nL5 Ranking Order:")
    print(results[["symbol", "regime_phase", "delta_t", "structural_rank"]])
    
    # Assertions
    # 1. FAIL symbol should be excluded
    assert "FAIL" not in results["symbol"].tolist()
    
    # 2. LOWQ (quality < 0.5) should be excluded
    assert "LOWQ" not in results["symbol"].tolist()
    
    # 3. Priority Order: EARLY > CONFIRMED > LATE
    # A (EARLY) should be first
    assert results.iloc[0]["symbol"] == "A"
    
    # 4. Tie-break: B (CONFIRMED, delta_t=20) > C (CONFIRMED, delta_t=10)
    assert results.iloc[1]["symbol"] == "B"
    assert results.iloc[2]["symbol"] == "C"
    
    # 5. D (LATE) should be last
    assert results.iloc[3]["symbol"] == "D"
    
    # 6. Verify legacy fields are NOT in output
    assert "ctle_score" not in results.columns
    assert "ctle_percentile_rank" not in results.columns
    
    print("\nL5 Prioritization PASSED.")

if __name__ == "__main__":
    test_l5_prioritization()
