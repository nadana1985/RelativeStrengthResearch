import os
import sys
import json
import hashlib
import platform

# Enforce environment locking immediately at import time
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"

# Prevent any other threaded BLAS implementations from overtaking
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["VECLIB_MAXIMUM_THREADS"] = "1"
os.environ["NUMEXPR_NUM_THREADS"] = "1"

import numpy as np

def _get_project_root():
    # Assuming this is in src_v2/layer4b/
    return os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))

def get_current_environment():
    """Captures the current runtime environment profile."""
    return {
        "architecture": platform.machine(),
        "numpy_version": np.__version__,
        "python_version": platform.python_version()
        # os_version could be added if strictly in baseline, but baseline requires these right now.
    }

def compute_environment_fingerprint(env_dict):
    """Computes SHA256 over deterministically serialized dictionary."""
    serialized = json.dumps(env_dict, sort_keys=True)
    return hashlib.sha256(serialized.encode('utf-8')).hexdigest()

def enforce_environment():
    """Validates the current environment against the constitutionally sealed baseline."""
    current_env = get_current_environment()
    root = _get_project_root()
    baseline_path = os.path.join(root, 'governance', 'environment_baseline.json')
    
    if not os.path.exists(baseline_path):
        print(f"FATAL: Environment baseline missing at {baseline_path}")
        sys.exit(1)
        
    with open(baseline_path, 'r') as f:
        baseline_env = json.load(f)
        
    baseline_fingerprint = compute_environment_fingerprint(baseline_env)
    current_fingerprint = compute_environment_fingerprint(current_env)
    
    if baseline_fingerprint != current_fingerprint:
        print("FATAL: Environment Lock Violation.")
        print(f"Expected Fingerprint: {baseline_fingerprint}")
        print(f"Current Fingerprint:  {current_fingerprint}")
        print(f"Current Environment:\n{json.dumps(current_env, indent=2)}")
        print("Execution requires sealed baseline matching to guarantee float64 determinism.")
        sys.exit(1)
        
    return current_fingerprint

# Execute enforcement immediately upon import.
ACTIVE_ENVIRONMENT_FINGERPRINT = enforce_environment()
