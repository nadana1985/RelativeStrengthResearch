import os
import json
import hashlib
import pandas as pd
import numpy as np
import shutil
import sys

def compute_sha256(file_path):
    """Compute SHA256 hash of a file's content."""
    sha256 = hashlib.sha256()
    with open(file_path, "rb") as f:
        while chunk := f.read(8192):
            sha256.update(chunk)
    return sha256.hexdigest()

def hash_df_rows(df):
    """Compute a hash for each row in a DataFrame for robust comparison."""
    return [hashlib.sha256(row.to_csv(index=False).encode()).hexdigest() for _, row in df.iterrows()]

def setup_mock_governance(tmpdir):
    gov_dir = os.path.join(tmpdir, "data", "governance")
    os.makedirs(gov_dir, exist_ok=True)
    
    weights = {
        "w_quality": 0.4,
        "w_ctle": 0.35,
        "w_structural": 0.25
    }
    with open(os.path.join(gov_dir, "l5_weights.json"), "w") as f:
        json.dump(weights, f)
        
    window = {
        "freeze_timestamp_ms": 1772668800000, # 2026-02-20
        "comment": "Test freeze timestamp"
    }
    with open(os.path.join(gov_dir, "DATA_WINDOW_v2.0.json"), "w") as f:
        json.dump(window, f)

def write_mock_data(tmpdir, extended=False):
    """Write mock L2.6, L2.7, and L4B data to the specified temp directory."""
    l26_dir = os.path.join(tmpdir, "data", "derived", "layer2_6")
    l27_dir = os.path.join(tmpdir, "data", "derived", "layer2_7")
    l4b_dir = os.path.join(tmpdir, "data", "derived", "layer5_ctle")
    os.makedirs(l26_dir, exist_ok=True)
    os.makedirs(l27_dir, exist_ok=True)
    os.makedirs(l4b_dir, exist_ok=True)
    
    dates = ["2026-01-01", "2026-01-08", "2026-01-15"]
    if not extended:
        dates = dates[:2]
        
    symbols = ["BTC", "ETH", "SOL"]
    
    data = []
    for d in dates:
        for s in symbols:
            data.append({
                "date": d,
                "symbol": s,
                "structural_state": "BULL_ACCELERATION",
                "slope": 0.1 if s == "BTC" else 0.05,
                "quality_score": 80 if s == "BTC" else 60,
                "ctle_percentile_rank": 70 if s == "BTC" else 40
            })
    
    df = pd.DataFrame(data)
    
    # Split and write
    df[["date", "symbol", "structural_state", "slope"]].to_parquet(
        os.path.join(l26_dir, "mock_structural_weekly.parquet")
    )
    df[["date", "symbol", "quality_score"]].to_parquet(
        os.path.join(l27_dir, "mock_quality_weekly.parquet")
    )
    df[["date", "symbol", "ctle_percentile_rank"]].to_parquet(
        os.path.join(l4b_dir, "results.parquet")
    )

def run_layer5(tmpdir):
    """Executes run_layer5_production.py using the provided temporary directory as the working base."""
    # We need to ensure the runner looks into our tmpdir
    # Since the runner uses hardcoded relative paths, we'll cd into the tmpdir
    # OR we can monkeypatch/mock the paths if we were unit testing, 
    # but the requirement says to use the public runner.
    # The runner assumes it's run from the project root.
    # We will temporarily symlink/copy the src_v2 into the tmpdir to make it a valid root.
    
    # Actually, a cleaner way for this environment:
    # Copy src_v2 into tmpdir, and run from there.
    shutil.copytree("f:\\RelativeStrengthResearch\\src_v2", os.path.join(tmpdir, "src_v2"))
    
    # Also need to ensure data/derived/layer5 exists for output
    os.makedirs(os.path.join(tmpdir, "data", "derived", "layer5"), exist_ok=True)
    
    import subprocess
    env = os.environ.copy()
    env["PYTHONPATH"] = tmpdir
    
    result = subprocess.run(
        [sys.executable, "src_v2/layer5/run_layer5_production.py"],
        cwd=tmpdir,
        env=env,
        capture_output=True,
        text=True
    )
    return result
