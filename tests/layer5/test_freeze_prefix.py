import os
import pytest
import tempfile
import shutil
import pandas as pd
from tests.layer5.conftest import setup_mock_governance, write_mock_data, run_layer5, hash_df_rows

def test_layer5_freeze_prefix():
    """
    GOAL: Adding future data must not change results before freeze timestamp.
    DETERMINISTIC GUARANTEE: Historical immutability.
    """
    tmpdir = tempfile.mkdtemp()
    freeze_date = "2026-01-08"
    
    try:
        setup_mock_governance(tmpdir)
        
        # 1) Run with base dataset (dates up to freeze)
        write_mock_data(tmpdir, extended=False)
        res1 = run_layer5(tmpdir)
        assert res1.returncode == 0
        
        artifact_path = os.path.join(tmpdir, "data", "derived", "layer5", "universe_dominance_weekly.parquet")
        df1 = pd.read_parquet(artifact_path)
        hashes1 = hash_df_rows(df1[df1["date"] <= freeze_date])
        
        # 2) Run with extended dataset (future dates)
        write_mock_data(tmpdir, extended=True)
        res2 = run_layer5(tmpdir)
        assert res2.returncode == 0
        
        df2 = pd.read_parquet(artifact_path)
        hashes2 = hash_df_rows(df2[df2["date"] <= freeze_date])
        
        # Assertion
        assert hashes1 == hashes2, "Prefix repaint detected: results before freeze changed after adding future data."
        print("Freeze prefix stability verified.")
        
    finally:
        shutil.rmtree(tmpdir)

if __name__ == "__main__":
    test_layer5_freeze_prefix()
