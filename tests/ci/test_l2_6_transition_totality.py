import pytest
import os
from src_v2.layer2_6.core.transition_matrix import TransitionMatrix, MATRIX_HASH, _validate_totality

GOLDEN_TRANSITION_MATRIX_HASH = os.environ.get("GOLDEN_TRANSITION_MATRIX_HASH", "MOCK_MUST_BE_PROVIDED_IN_CI")

def test_l2_6_transition_totality():
    # 1. Runtime matrix totality validation (6x7 completeness)
    try:
        _validate_totality()
    except Exception as e:
        raise AssertionError(f"Transition Matrix Totality Failed: {str(e)}")
        
    # 2. Transition matrix drift detection
    if GOLDEN_TRANSITION_MATRIX_HASH == "MOCK_MUST_BE_PROVIDED_IN_CI":
        pytest.skip("Golden transition matrix hash not provided to CI environment.")
        
    if MATRIX_HASH != GOLDEN_TRANSITION_MATRIX_HASH:
        raise AssertionError(
            f"Transition Matrix Drift Detected!\n"
            f"Expected Registry TRANSITION_MATRIX_HASH: {GOLDEN_TRANSITION_MATRIX_HASH}\n"
            f"Calculated Runtime MATRIX_HASH: {MATRIX_HASH}\n"
            f"Tier 1 Determinism Invariant Violated. State mappings have been illicitly mutated."
        )
