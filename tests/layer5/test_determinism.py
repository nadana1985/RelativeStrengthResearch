import os
import pytest
import tempfile
import shutil
import sys
from tests.layer5.conftest import setup_mock_governance, write_mock_data, run_layer5, compute_sha256

def test_layer5_repeatability():
    """
    GOAL: Running Layer-5 twice with identical inputs must produce identical artifact hashes.
    DETERMINISTIC GUARANTEE: Bit-for-bit repeatability.
    """
    tmpdir1 = tempfile.mkdtemp()
    tmpdir2 = tempfile.mkdtemp()
    
    try:
        # Run 1
        setup_mock_governance(tmpdir1)
        write_mock_data(tmpdir1)
        res1 = run_layer5(tmpdir1)
        assert res1.returncode == 0, f"Run 1 failed: {res1.stderr}"
        
        artifact_path1 = os.path.join(tmpdir1, "data", "derived", "layer5", "universe_dominance_weekly.parquet")
        hash1 = compute_sha256(artifact_path1)
        
        # Run 2 (identical inputs)
        setup_mock_governance(tmpdir2)
        write_mock_data(tmpdir2)
        res2 = run_layer5(tmpdir2)
        assert res2.returncode == 0, f"Run 2 failed: {res2.stderr}"
        
        artifact_path2 = os.path.join(tmpdir2, "data", "derived", "layer5", "universe_dominance_weekly.parquet")
        hash2 = compute_sha256(artifact_path2)
        
        # Assertion
        assert hash1 == hash2, "Nondeterministic execution detected: artifact hashes differ."
        print(f"Repeatability verified. Hash: {hash1}")
        
    finally:
        shutil.rmtree(tmpdir1)
        shutil.rmtree(tmpdir2)

if __name__ == "__main__":
    test_layer5_repeatability()
