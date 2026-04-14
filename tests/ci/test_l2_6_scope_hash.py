import pytest
import os
from .ci_utils import compute_determinism_scope_hash, compute_code_identity_hash

GOLDEN_DETERMINISM_SCOPE_HASH = os.environ.get("GOLDEN_DETERMINISM_SCOPE_HASH", "MOCK")
GOLDEN_CODE_IDENTITY_HASH = os.environ.get("GOLDEN_CODE_IDENTITY_HASH", "MOCK")

ENV_CONTAINER_SHA = os.environ.get("ENV_CONTAINER_SHA", "unknown")
ENV_NUMPY_VERSION = os.environ.get("ENV_NUMPY_VERSION", "unknown")
ENV_OS_ENVIRONMENT = os.environ.get("ENV_OS_ENVIRONMENT", "unknown")
ENV_PYTHON_VERSION = os.environ.get("ENV_PYTHON_VERSION", "unknown")
ENV_UNIVERSE_HASH = os.environ.get("ENV_UNIVERSE_HASH", "unknown")
L2_6_CORE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'src_v2', 'layer2_6'))

def test_l2_6_scope_hash():
    if GOLDEN_DETERMINISM_SCOPE_HASH == "MOCK" or GOLDEN_CODE_IDENTITY_HASH == "MOCK":
        pytest.skip("Golden environment hashes not provided.")
        
    calculated_scope_hash = compute_determinism_scope_hash(
        numpy_version=ENV_NUMPY_VERSION,
        python_version=ENV_PYTHON_VERSION,
        os_environment=ENV_OS_ENVIRONMENT,
        container_sha=ENV_CONTAINER_SHA,
        universe_snapshot_hash=ENV_UNIVERSE_HASH
    )
    
    if calculated_scope_hash != GOLDEN_DETERMINISM_SCOPE_HASH:
        raise AssertionError(
            f"Determinism Scope Drift Detected!\n"
            f"Expected Registry Scope Hash: {GOLDEN_DETERMINISM_SCOPE_HASH}\n"
            f"Calculated Runtime Scope Hash: {calculated_scope_hash}\n"
            f"The underlying execution container geometry has mutated."
        )
        
    calculated_code_identity = compute_code_identity_hash(L2_6_CORE_DIR)
    
    if calculated_code_identity != GOLDEN_CODE_IDENTITY_HASH:
         raise AssertionError(
            f"Code Identity Drift Detected!\n"
            f"Expected Registry Code Identity: {GOLDEN_CODE_IDENTITY_HASH}\n"
            f"Calculated Code Identity: {calculated_code_identity}\n"
            f"Core structural files have been modified without a valid governance registry rewrite."
        )
