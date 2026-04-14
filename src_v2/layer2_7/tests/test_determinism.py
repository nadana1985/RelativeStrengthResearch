"""
Layer 2.7 - Determinism Self-Test (Integration)

Double-run full system pipeline test:
- Same input
- Same environment
- Compare SHA256 of entire output dataframe
- Fail if mismatch
"""
import pandas as pd
import hashlib

from src_v2.layer2_7.tests.test_metrics import generate_dummy_l2_6_data
from src_v2.layer2_7.core.metrics.quality import QualityScoreMetric

def run_l2_7_pipeline(df: pd.DataFrame) -> pd.DataFrame:
    """Simulates full L2.7 execution to produce output artifact dataframe."""
    metric = QualityScoreMetric()
    
    dates = []
    c_scores = []
    e_scores = []
    s_scores = []
    q_scores = []
    
    for idx in range(len(df)):
        q_score = metric.update(idx, df)
        dates.append(df.at[idx, "date"])
        c_scores.append(metric.compression.get_value())
        s_scores.append(metric.strength.get_value())
        e_scores.append(metric.exhaustion.get_value())
        q_scores.append(q_score)
        
    df_out = pd.DataFrame({
        "date": dates,
        "compression_score": c_scores,
        "exhaustion_score": e_scores,
        "strength_score": s_scores,
        "quality_score": q_scores
    })
    # Reset index to guarantee determinism
    df_out.reset_index(drop=True, inplace=True)
    return df_out

def compute_dataframe_sha256(df: pd.DataFrame) -> str:
    # Convert to CSV string, encode bytes, hash
    df_bytes = df.to_csv(index=False).encode('utf-8')
    return hashlib.sha256(df_bytes).hexdigest()

def test_full_pipeline_determinism():
    df_input = generate_dummy_l2_6_data(100)
    
    # Run 1
    out1 = run_l2_7_pipeline(df_input)
    hash1 = compute_dataframe_sha256(out1)
    
    # Run 2
    out2 = run_l2_7_pipeline(df_input)
    hash2 = compute_dataframe_sha256(out2)
    
    if hash1 != hash2:
        raise ValueError(f"Tier 2 Halt: Determinism test failed. {hash1} != {hash2}")
    
    print("[PASS] Full Pipeline Determinism Self-Test")

if __name__ == "__main__":
    test_full_pipeline_determinism()
