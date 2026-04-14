import sys
import os
sys.path.insert(0, os.path.abspath("src_v2"))
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"

import numpy as np
from layer2.pipeline import run_layer2_full
from layer2.core.rs_math import compute_rs
from layer2.enforcement.exceptions import ConstitutionalViolation
from layer2.enforcement.invariant_runner import run_all_invariants

req_py = f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
req_np = np.__version__

alt_t = [(1, 10.0), (2, 10.5), (3, 11.0), (4, 10.8), (5, 12.0)]
btc_t = [(1, 100.0), (2, 101.0), (3, 102.0), (4, 105.0), (5, 110.0)]
freeze = 4

gov = dict(
    constitution_version="v1.0",
    environment_fingerprint="abc123",
    code_identity_hash="def456",
    execution_registry_hash="ghi789",
    dag_identity_hash="jkl012",
)

def run_full(alt=None, btc=None, f=None, np_ver=None):
    return run_layer2_full(
        symbol="ETH",
        alt_series=(alt or alt_t).copy(),
        btc_series=(btc or btc_t).copy(),
        freeze_timestamp=f or freeze,
        required_python_version=req_py,
        required_numpy_version=np_ver or req_np,
        **gov
    )

print("PHASE 1 — Diagnostic Downgrade Verification")

# Ensure the pipeline runs cleanly and we can grab the diagnostic ULPs
try:
    j1, h1 = run_full()
    print("  Pipeline ran cleanly (no exception).")
    ulp_val = getattr(run_all_invariants, "last_cumulative_ulp", None)
    print(f"  run_all_invariants.last_cumulative_ulp = {ulp_val}")
    p1 = ulp_val is not None
except Exception as e:
    print(f"  FAIL: pipeline crashed: {e}")
    p1 = False

print(f"  Diagnostic downgrade correctly applied: {'YES' if p1 else 'NO'}\n")

print("PHASE 2 — Determinism Regression")
j2, h2 = run_full()
p2 = j1 == j2 and h1 == h2
print(f"  JSON identical: {j1 == j2}")
print(f"  Hash identical: {h1 == h2}")
print(f"  Determinism stable: {'YES' if p2 else 'NO'}\n")


print("PHASE 3 — Freeze Stability")
alt_future = alt_t + [(6, 15.0), (7, 16.0)]
btc_future = btc_t + [(6, 115.0), (7, 120.0)]
j3, h3 = run_full(alt=alt_future, btc=btc_future)
p3 = j1 == j3 and h1 == h3
print(f"  JSON identical: {j1 == j3}")
print(f"  Hash identical: {h1 == h3}")
print(f"  Freeze propagation stable: {'YES' if p3 else 'NO'}\n")


print("PHASE 4 — Environment Guard")
p4 = False
try:
    run_full(np_ver="0.0.0")
except ConstitutionalViolation:
    p4 = True
print(f"  ConstitutionalViolation raised: {p4}")
print(f"  Environment enforcement active: {'YES' if p4 else 'NO'}\n")

print("=" * 60)
print("Layer 2 Final Status (Post-Diagnostic Downgrade):")
print("-" * 60)
print(f"- Diagnostic downgrade correctly applied: {'YES' if p1 else 'NO'}")
print(f"- Determinism stable:                     {'YES' if p2 else 'NO'}")
print(f"- Freeze propagation stable:              {'YES' if p3 else 'NO'}")
print(f"- Environment enforcement active:         {'YES' if p4 else 'NO'}")
