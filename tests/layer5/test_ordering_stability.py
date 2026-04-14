import os
import pytest
import tempfile
import shutil
import pandas as pd
from tests.layer5.conftest import setup_mock_governance, write_mock_data, run_layer5

def test_layer5_ordering_stability():
    """
    GOAL: Ensure artifact ordering is deterministic (date ASC, symbol ASC).
    DETERMINISTIC GUARANTEE: Uniform sorting regardless of input shuffle.
    """
    tmpdir = tempfile.mkdtemp()
    
    try:
        setup_mock_governance(tmpdir)
        write_mock_data(tmpdir, extended=True)
        
        # Shuffle upstream inputs
        l26_path = os.path.join(tmpdir, "data", "derived", "layer2_6", "mock_structural_weekly.parquet")
        l27_path = os.path.join(tmpdir, "data", "derived", "layer2_7", "mock_quality_weekly.parquet")
        l4b_path = os.path.join(tmpdir, "data", "derived", "layer5_ctle", "results.parquet")
        
        for p in [l26_path, l27_path, l4b_path]:
            df = pd.read_parquet(p)
            df_shuffled = df.sample(frac=1).reset_index(drop=True)
            df_shuffled.to_parquet(p)
            
        # Run Layer-5
        res = run_layer5(tmpdir)
        assert res.returncode == 0
        
        artifact_path = os.path.join(tmpdir, "data", "derived", "layer5", "universe_dominance_weekly.parquet")
        df_final = pd.read_parquet(artifact_path)
        
        # Assertion: Must be sorted by date ASC, symbol ASC
        df_sorted = df_final.sort_values(["date", "symbol"]).reset_index(drop=True)
        
        # Check if identical (including order)
        pd.testing.assert_frame_equal(df_final, df_sorted)
        print("Ordering stability verified.")
        
    finally:
        shutil.rmtree(tmpdir)

if __name__ == "__main__":
    test_layer5_ordering_stability()
