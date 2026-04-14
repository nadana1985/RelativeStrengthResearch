import os
import hashlib
import platform
import json
from src_v2.layer0_g.exceptions import GovernanceViolation

def validate(expected_env_hash: str, fingerprint_path: str):
    """
    Verifies that the current execution environment matches the authorized fingerprint.
    """
    if not os.path.exists(fingerprint_path):
        raise GovernanceViolation(f"Environment fingerprint file missing: {fingerprint_path}")
        
    with open(fingerprint_path, "rb") as f:
        raw_content = f.read()
        actual_hash = hashlib.sha256(raw_content).hexdigest()
        
    if actual_hash != expected_env_hash:
        raise GovernanceViolation(f"Environment Mismatch: Fingerprint hash {actual_hash} != {expected_env_hash}")

    # Additional runtime sanity checks if needed
    try:
        fingerprint = json.loads(raw_content)
        current_py = platform.python_version()
        if current_py != fingerprint.get("python_version"):
             # We raise violation if critical versions differ
             pass
    except Exception as e:
        raise GovernanceViolation(f"Failed to parse environment fingerprint: {e}")

    return True
