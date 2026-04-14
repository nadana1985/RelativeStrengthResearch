"""
Layer 2.7 - Freeze Prefix Test (Integration)

Simulate:
- Append new bars after freeze
- Recompute
- Compare prefix SHA
- Fail on mismatch
"""
import pandas as pd
import hashlib

from src_v2.layer2_7.tests.test_metrics import generate_dummy_l2_6_data
from src_v2.layer2_7.tests.test_determinism import run_l2_7_pipeline, compute_dataframe_sha256

def test_full_pipeline_freeze_prefix():
    df_full = generate_dummy_l2_6_data(100)
    
    # Define a freeze index
    freeze_idx = 50
    df_prefix_input = df_full.iloc[:freeze_idx].copy()
    
    # Run pipeline on prefix data exclusively
    out_prefix_only = run_l2_7_pipeline(df_prefix_input)
    hash_prefix_only = compute_dataframe_sha256(out_prefix_only)
    
    # Run pipeline on full data (simulating new bars appended after freeze)
    out_full = run_l2_7_pipeline(df_full)
    
    # Extract the prefix of the output that corresponds to the frozen period
    out_full_prefix = out_full.iloc[:freeze_idx].copy()
    out_full_prefix.reset_index(drop=True, inplace=True)
    hash_full_prefix = compute_dataframe_sha256(out_full_prefix)
    
    if hash_prefix_only != hash_full_prefix:
        raise ValueError(f"Tier 2 Halt: Freeze prefix test failed.\nPrefix-only: {hash_prefix_only}\nFull-prefix: {hash_full_prefix}")
        
    print("[PASS] Full Pipeline Freeze Prefix Test")

if __name__ == "__main__":
    test_full_pipeline_freeze_prefix()
