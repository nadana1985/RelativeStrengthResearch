import pytest
import subprocess
import os
import shutil

# This test requires calling the pipeline orchestrator in two isolated subprocesses
PIPELINE_ENTRYPOINT = os.environ.get("PIPELINE_ENTRYPOINT", "python -m src_v2.layer2_6.runtime.orchestrator")

def test_l2_6_determinism_double_run(tmp_path):
    if not os.environ.get("CI_RUN"):
        pytest.skip("Double run audit must execute under strict CI containerized isolation.")
        
    out_a = tmp_path / "A.parquet"
    out_b = tmp_path / "B.parquet"
    
    env_a = os.environ.copy()
    env_a["L2_6_OUTPUT_TARGET"] = str(out_a)
    result_a = subprocess.run(PIPELINE_ENTRYPOINT, shell=True, env=env_a, capture_output=True)
    if result_a.returncode != 0:
        raise AssertionError(f"Execution A failed: {result_a.stderr.decode()}")
        
    env_b = os.environ.copy()
    env_b["L2_6_OUTPUT_TARGET"] = str(out_b)
    result_b = subprocess.run(PIPELINE_ENTRYPOINT, shell=True, env=env_b, capture_output=True)
    if result_b.returncode != 0:
        raise AssertionError(f"Execution B failed: {result_b.stderr.decode()}")
        
    from .ci_utils import compute_full_artifact_hash, compute_canonical_prefix_hash
    freeze_ms = int(os.environ.get("FREEZE_TIMESTAMP_MS", "0"))
    
    full_a = compute_full_artifact_hash(str(out_a))
    full_b = compute_full_artifact_hash(str(out_b))
    
    if full_a != full_b:
        raise AssertionError(f"Determinism Failed: Full Artifact SHA mismatch.\nA: {full_a}\nB: {full_b}")
        
    prefix_a = compute_canonical_prefix_hash(str(out_a), freeze_ms)
    prefix_b = compute_canonical_prefix_hash(str(out_b), freeze_ms)
    
    if prefix_a != prefix_b:
        raise AssertionError(f"Determinism Failed: Prefix SHA mismatch.\nA: {prefix_a}\nB: {prefix_b}")
