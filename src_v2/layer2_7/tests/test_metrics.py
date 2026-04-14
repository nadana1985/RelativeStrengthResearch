"""
Layer 2.7 - Individual Metric Determinism and Freeze Prefix Tests
"""
import pandas as pd
import numpy as np
import hashlib
import pytest
from src_v2.layer2_7.core.metrics.compression import CompressionScoreMetric
from src_v2.layer2_7.core.metrics.strength import StrengthScoreMetric
from src_v2.layer2_7.core.metrics.exhaustion import ExhaustionScoreMetric
from src_v2.layer2_7.core.metrics.cleanliness import CleanlinessMetric
from src_v2.layer2_7.core.metrics.quality import QualityScoreMetric

def generate_dummy_l2_6_data(num_bars: int = 50) -> pd.DataFrame:
    """Generates deterministic mock data conforming to L2_6 structural state."""
    np.random.seed(42)
    dates = pd.date_range("2020-01-01", periods=num_bars, freq="W-MON", tz="UTC")
    df = pd.DataFrame({
        "date": dates,
        "open": np.random.uniform(100, 200, num_bars).astype(np.float64),
        "high": np.random.uniform(200, 300, num_bars).astype(np.float64),
        "low": np.random.uniform(50, 100, num_bars).astype(np.float64),
        "close": np.random.uniform(100, 200, num_bars).astype(np.float64),
        "structural_state": ["BULL_REGIME"] * (num_bars // 2) + ["BEAR_REGIME"] * (num_bars - num_bars // 2),
        "swing_high_flag": np.zeros(num_bars, dtype=np.float64),
        "swing_low_flag": np.zeros(num_bars, dtype=np.float64),
    })
    return df

def run_metric(df: pd.DataFrame, metric_class) -> pd.Series:
    """Run metric on all rows deterministically."""
    metric = metric_class()
    scores = []
    for idx in range(len(df)):
        score = metric.update(idx, df)
        scores.append(score)
    return pd.Series(scores, dtype=np.float64)

def hash_series(s: pd.Series) -> str:
    """Deterministic hash of a float64 series."""
    return hashlib.sha256(s.values.tobytes()).hexdigest()

@pytest.mark.parametrize("metric_class", [
    CompressionScoreMetric,
    StrengthScoreMetric,
    ExhaustionScoreMetric,
    CleanlinessMetric,
    QualityScoreMetric
])
def test_determinism(metric_class):
    df = generate_dummy_l2_6_data(50)
    
    # Run 1
    res1 = run_metric(df, metric_class)
    hash1 = hash_series(res1)
    
    # Run 2
    res2 = run_metric(df, metric_class)
    hash2 = hash_series(res2)
    
    assert hash1 == hash2, f"Determinism failure for {metric_class.__name__}"
    print(f"[PASS] Determinism: {metric_class.__name__}")

@pytest.mark.parametrize("metric_class", [
    CompressionScoreMetric,
    StrengthScoreMetric,
    ExhaustionScoreMetric,
    CleanlinessMetric,
    QualityScoreMetric
])
def test_freeze_prefix(metric_class):
    df_full = generate_dummy_l2_6_data(50)
    freeze_idx = 25
    df_prefix = df_full.iloc[:freeze_idx].copy()
    
    res_full = run_metric(df_full, metric_class)
    res_prefix = run_metric(df_prefix, metric_class)
    
    hash_full_prefix = hash_series(res_full.iloc[:freeze_idx])
    hash_prefix = hash_series(res_prefix)
    
    assert hash_full_prefix == hash_prefix, f"Freeze prefix failure for {metric_class.__name__}"
    print(f"[PASS] Freeze Prefix: {metric_class.__name__}")

if __name__ == "__main__":
    test_determinism(CompressionScoreMetric)
    test_freeze_prefix(CompressionScoreMetric)
    
    test_determinism(StrengthScoreMetric)
    test_freeze_prefix(StrengthScoreMetric)
    
    test_determinism(ExhaustionScoreMetric)
    test_freeze_prefix(ExhaustionScoreMetric)
    
    test_determinism(CleanlinessMetric)
    test_freeze_prefix(CleanlinessMetric)
    
    test_determinism(QualityScoreMetric)
    test_freeze_prefix(QualityScoreMetric)
