"""
Layer 2.7 - Resource Determinism Test

Validates that altering thread profiles does not break SHA256 determinism.
"""
import os
import subprocess
import sys

def run_worker_with_threads(num_threads: int) -> str:
    """Runs the worker script with specific thread count limits."""
    env = os.environ.copy()
    
    thread_str = str(num_threads)
    
    # Overwrite all standard math/threading limits
    env["OMP_NUM_THREADS"] = thread_str
    env["OPENBLAS_NUM_THREADS"] = thread_str
    env["MKL_NUM_THREADS"] = thread_str
    env["VECLIB_MAXIMUM_THREADS"] = thread_str
    env["NUMEXPR_NUM_THREADS"] = thread_str
    env["PYTHONPATH"] = "."
    
    script_path = os.path.join(
        "src_v2", "layer2_7", "tests", "worker_resource_test.py"
    )
    
    result = subprocess.run(
        [sys.executable, script_path],
        env=env,
        capture_output=True,
        text=True,
        check=True
    )
    
    # Return the clean hash output
    return result.stdout.strip()

def test_resource_determinism():
    print("Executing Resource Determinism Matrix...")
    
    thread_profiles = [1, 2, 4, 8]
    baseline_hash = None
    
    for threads in thread_profiles:
        print(f"  Running with {threads} threads...")
        current_hash = run_worker_with_threads(threads)
        print(f"    -> SHA256: {current_hash}")
        
        if baseline_hash is None:
            baseline_hash = current_hash
        else:
            if current_hash != baseline_hash:
                raise ValueError(
                    f"Tier 1 Halt: Output instability detected across thread profiles!\n"
                    f"Expected (baseline): {baseline_hash}\n"
                    f"Obtained (threads={threads}): {current_hash}"
                )

    print("\n[PASS] Resource Determinism Invariant Verified.")
    print("Hardware thread scaling did not alter computational outcome.")

if __name__ == "__main__":
    test_resource_determinism()
