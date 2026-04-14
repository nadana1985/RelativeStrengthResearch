import argparse
import sys
import os
import subprocess

def main():
    print("=================================================================")
    print(" L2 & L2.6 DETERMINISTIC CI ENFORCEMENT RUNNER ")
    print("=================================================================")
    
    # 1. Capture Environment Fingerprint rigidly prior to pytest launch
    import platform
    import numpy as np
    
    python_ver = platform.python_version()
    numpy_ver = np.__version__
    os_env = platform.machine()
    
    print(f"[Fingerprint] Python: {python_ver}")
    print(f"[Fingerprint] NumPy:  {numpy_ver}")
    print(f"[Fingerprint] OS:     {os_env}")
    
    # Pass dynamically captured fingerprints to the pytest environment
    env = os.environ.copy()
    env["ENV_PYTHON_VERSION"] = python_ver
    env["ENV_NUMPY_VERSION"] = numpy_ver
    env["ENV_OS_ENVIRONMENT"] = os_env
    env["CI_RUN"] = "1"
    
    # Run the strict pytest suite
    ci_dir = os.path.dirname(os.path.abspath(__file__))
    
    print("\n[Executing Constitutional Assertions]")
    # Execute pytest without capturing to preserve failure verbosity directly to CI output logs.
    result = subprocess.run([sys.executable, "-m", "pytest", ci_dir, "-v", "--tb=short"], env=env)
    
    if result.returncode != 0:
        print("\n[FAIL] TIER-1 GOVERNANCE INVARIANT BREACHED.")
        sys.exit(1)
        
    print("\n[PASS] All deterministic contracts validated.")
    print("Deterministic CI Harness enforces Tier-1 invariants,")
    print("prevents silent numeric drift,")
    print("prevents structural repaint,")
    print("and guarantees constitutional compliance.")
    sys.exit(0)

if __name__ == "__main__":
    main()
