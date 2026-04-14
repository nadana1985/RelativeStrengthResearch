import json
from pathlib import Path
from tools.update_execution_registry import capture_environment_fingerprint

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
FINGERPRINT_PATH = PROJECT_ROOT / "data" / "governance" / "environment_fingerprint.json"

def validate_environment():
    """
    Validates the current environment against the fingerprint baseline.
    """
    if not FINGERPRINT_PATH.exists():
        raise FileNotFoundError(f"Environment fingerprint baseline missing: {FINGERPRINT_PATH}")

    with open(FINGERPRINT_PATH, "r", encoding="utf-8") as f:
        baseline = json.load(f)

    current = capture_environment_fingerprint()

    mismatches = {}
    
    # Critical keys that must match exactly
    critical_keys = [
        "python_version", 
        "numpy_version", 
        "architecture", 
        "platform"
    ]

    for key in critical_keys:
        if current.get(key) != baseline.get(key):
            mismatches[key] = {
                "baseline": baseline.get(key),
                "current": current.get(key)
            }

    if mismatches:
        # We report all mismatches for transparency
        raise RuntimeError(f"Environment Mismatch Detected! Pipeline execution aborted.\nMismatches: {json.dumps(mismatches, indent=2)}")

    return True

if __name__ == "__main__":
    try:
        if validate_environment():
            print("Environment Validation: PASSED")
    except Exception as e:
        print(f"ERROR: {e}")
