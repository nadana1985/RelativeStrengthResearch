import pytest
import os
from .ci_utils import compute_canonical_prefix_hash

ARTIFACT_T1_PATH = os.environ.get("ARTIFACT_T1_PATH")
ARTIFACT_T2_PATH = os.environ.get("ARTIFACT_T2_PATH")
FREEZE_TIMESTAMP_MS = int(os.environ.get("FREEZE_TIMESTAMP_MS", "0"))

def test_l2_6_prefix_freeze():
    if not ARTIFACT_T1_PATH or not ARTIFACT_T2_PATH:
        pytest.skip("Prefix freeze validation requires providing explicit T1 and T2 baseline artifacts.")
        
    prefix_t1 = compute_canonical_prefix_hash(ARTIFACT_T1_PATH, FREEZE_TIMESTAMP_MS)
    prefix_t2 = compute_canonical_prefix_hash(ARTIFACT_T2_PATH, FREEZE_TIMESTAMP_MS)
    
    if prefix_t1 != prefix_t2:
        raise AssertionError(
            f"Repaint Invariant Violated!\n"
            f"T1 Prefix SHA256: {prefix_t1}\n"
            f"T2 Prefix SHA256: {prefix_t2}\n"
            f"Data appended after the freeze index has retroactively mutated downstream structural states."
        )
