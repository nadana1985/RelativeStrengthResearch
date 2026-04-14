"""
Layer 2.7 - Resource Determinism Matrix Worker

Runs the L2.7 pipeline and outputs the SHA256 of the resulting dataframe.
Called via subprocess with modified environment variables to test thread safety.
"""
import sys
import pandas as pd
from src_v2.layer2_7.tests.test_metrics import generate_dummy_l2_6_data
from src_v2.layer2_7.tests.test_determinism import run_l2_7_pipeline, compute_dataframe_sha256

def main():
    # 1. Generate standard deterministic dataset
    df = generate_dummy_l2_6_data(200)
    
    # 2. Run pipeline
    df_out = run_l2_7_pipeline(df)
    
    # 3. Compute hash
    hash_val = compute_dataframe_sha256(df_out)
    
    # 4. Print hash to stdout
    print(hash_val)

if __name__ == "__main__":
    main()
