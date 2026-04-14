import os
import pytest
import tempfile
import shutil
import pandas as pd
from tests.layer5.conftest import setup_mock_governance, write_mock_data, run_layer5, hash_df_rows

def test_layer5_cross_asset_isolation():
    """
    GOAL: Changing one asset must not change ranking results of other assets.
    DETERMINISTIC GUARANTEE: Cross-asset isolation.
    """
    tmpdir = tempfile.mkdtemp()
    
    try:
        setup_mock_governance(tmpdir)
        
        # 1) Base Run (BTC, ETH, SOL)
        write_mock_data(tmpdir, extended=False)
        res1 = run_layer5(tmpdir)
        assert res1.returncode == 0
        
        artifact_path = os.path.join(tmpdir, "data", "derived", "layer5", "universe_dominance_weekly.parquet")
        df1 = pd.read_parquet(artifact_path)
        
        # Save hashes for ETH and SOL
        eth_sol_hashes1 = hash_df_rows(df1[df1["symbol"].isin(["ETH", "SOL"])])
        
        # 2) Modified Run (Drastically change BTC)
        l26_path = os.path.join(tmpdir, "data", "derived", "layer2_6", "mock_structural_weekly.parquet")
        l27_path = os.path.join(tmpdir, "data", "derived", "layer2_7", "mock_quality_weekly.parquet")
        l4b_path = os.path.join(tmpdir, "data", "derived", "layer5_ctle", "results.parquet")
        
        for p in [l26_path, l27_path, l4b_path]:
            df = pd.read_parquet(p)
            # Drastically change BTC values
            if "slope" in df.columns:
                df.loc[df["symbol"] == "BTC", "slope"] = -0.5
            if "quality_score" in df.columns:
                df.loc[df["symbol"] == "BTC", "quality_score"] = 5
            if "ctle_percentile_rank" in df.columns:
                df.loc[df["symbol"] == "BTC", "ctle_percentile_rank"] = 5
            df.to_parquet(p)
            
        res2 = run_layer5(tmpdir)
        assert res2.returncode == 0
        
        df2 = pd.read_parquet(artifact_path)
        eth_sol_hashes2 = hash_df_rows(df2[df2["symbol"].isin(["ETH", "SOL"])])
        
        # Assertion
        assert eth_sol_hashes1 == eth_sol_hashes2, "Cross-asset contamination detected: ETH/SOL results changed after BTC modification."
        print("Cross-asset isolation verified.")
        
    finally:
        shutil.rmtree(tmpdir)

if __name__ == "__main__":
    test_layer5_cross_asset_isolation()
