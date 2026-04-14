import pytest
from .ci_utils import compute_canonical_prefix_hash, compute_full_artifact_hash
import sys
import os

# Registry golden baselines would be loaded securely in CI environment. 
# We explicitly assert environment consistency.
# For CI test runner framing, these values would be provided by github actions or vault context.
GOLDEN_PREFIX_SHA = os.environ.get("GOLDEN_PREFIX_SHA", "MOCK_MUST_BE_PROVIDED_IN_CI")
GOLDEN_FULL_SHA = os.environ.get("GOLDEN_FULL_SHA", "MOCK_MUST_BE_PROVIDED_IN_CI")
FREEZE_TIMESTAMP_MS = int(os.environ.get("FREEZE_TIMESTAMP_MS", "0"))
ARTIFACT_PATH = os.environ.get("ARTIFACT_PATH", "data/governed/L2_6/baseline.parquet")

def test_l2_prefix_regression():
    if GOLDEN_PREFIX_SHA == "MOCK_MUST_BE_PROVIDED_IN_CI":
        pytest.skip("No golden registry hashes provided. CI environment must supply strict baseline parameters.")
        
    if not os.path.exists(ARTIFACT_PATH):
        raise AssertionError(f"Artifact payload not found at {ARTIFACT_PATH}")
        
    calculated_prefix_sha = compute_canonical_prefix_hash(ARTIFACT_PATH, FREEZE_TIMESTAMP_MS)
    
    if calculated_prefix_sha != GOLDEN_PREFIX_SHA:
        raise AssertionError(
            f"L2 Prefix Regression Detected!\n"
            f"Expected Registry PREFIX_SHA256: {GOLDEN_PREFIX_SHA}\n"
            f"Calculated Runtime PREFIX_SHA256: {calculated_prefix_sha}\n"
            f"Tier 1 Numeric Invariant Violated."
        )
