import os
import sys
import json
import hashlib
import platform
import numpy as np

os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["VECLIB_MAXIMUM_THREADS"] = "1"
os.environ["NUMEXPR_NUM_THREADS"] = "1"

def _get_project_root():
    return os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))

def get_current_environment():
    return {
        "architecture": platform.machine(),
        "numpy_version": np.__version__,
        "python_version": platform.python_version()
    }

def compute_environment_fingerprint(env_dict):
    serialized = json.dumps(env_dict, sort_keys=True)
    return hashlib.sha256(serialized.encode('utf-8')).hexdigest()

def enforce_environment():
    current_env = get_current_environment()
    root = _get_project_root()
    baseline_path = os.path.join(root, 'governance', 'environment_baseline.json')
    
    if not os.path.exists(baseline_path):
        raise FileNotFoundError(f"Environment baseline missing at {baseline_path}")
        
    with open(baseline_path, 'r') as f:
        baseline_env = json.load(f)
        
    baseline_fingerprint = compute_environment_fingerprint(baseline_env)
    current_fingerprint = compute_environment_fingerprint(current_env)
    
    if baseline_fingerprint != current_fingerprint:
        raise RuntimeError("Environment Lock Violation.")
        
    return current_fingerprint

ACTIVE_ENVIRONMENT_FINGERPRINT = enforce_environment()
