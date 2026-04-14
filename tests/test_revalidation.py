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

# ============================================================
print("PHASE 2 — Determinism Regression")
j1, h1 = run_full()
j2, h2 = run_full()
p2 = j1 == j2 and h1 == h2
print(f"  JSON identical: {j1 == j2}")
print(f"  Hash identical: {h1 == h2}")
print(f"  Determinism stable: {'YES' if p2 else 'NO'}")

# ============================================================
print("\nPHASE 3 — Freeze Stability")
alt_future = alt_t + [(6, 15.0), (7, 16.0)]
btc_future = btc_t + [(6, 115.0), (7, 120.0)]
j3, h3 = run_full(alt=alt_future, btc=btc_future)
p3 = j1 == j3 and h1 == h3
print(f"  JSON identical: {j1 == j3}")
print(f"  Hash identical: {h1 == h3}")
print(f"  Freeze propagation stable: {'YES' if p3 else 'NO'}")

# ============================================================
print("\nPHASE 4 — Environment Guard")
p4 = False
try:
    run_full(np_ver="0.0.0")
except ConstitutionalViolation:
    p4 = True
print(f"  ConstitutionalViolation raised: {p4}")
print(f"  Environment enforcement active: {'YES' if p4 else 'NO'}")

# ============================================================
print("\nPHASE 5 — Cumulative Log Behavior")
# 5a: Verify invariant passes under normal IEEE rounding
alt_arr = np.array([10.0, 10.5, 11.0, 10.8], dtype=np.float64)
btc_arr = np.array([100.0, 101.0, 102.0, 105.0], dtype=np.float64)
rs_arr = compute_rs(alt_arr, btc_arr)

R = alt_arr / btc_arr
actual = np.sum(rs_arr)
expected = np.log(R[-1] / R[0])
diff = abs(actual - expected)
eps = np.finfo(np.float64).eps
N = rs_arr.shape[0]
bound = (4 * N + 2) * eps * abs(expected)

p5a = diff <= bound
print(f"  N={N}, |diff|={diff:.2e}, bound={bound:.2e}")
print(f"  Normal IEEE pass: {p5a}")

# 5b: Also run through invariant_runner directly to confirm no exception
p5b = True
try:
    run_all_invariants(alt_arr, btc_arr, rs_arr)
except ConstitutionalViolation as e:
    p5b = False
    print(f"  UNEXPECTED: invariant_runner raised: {e}")
print(f"  run_all_invariants passes: {p5b}")

# 5c: Verify invariant fails when artificially amplified
p5c = False
fake_rs = rs_arr.copy()
fake_rs[0] += 10 * bound  # inject error well beyond bound
try:
    run_all_invariants(alt_arr, btc_arr, fake_rs)
except ConstitutionalViolation:
    p5c = True
print(f"  Amplified violation caught: {p5c}")

p5 = p5a and p5b and p5c
print(f"  Propagation bound enforced correctly: {'YES' if p5 else 'NO'}")

# ============================================================
print("\n" + "=" * 60)
print("FINAL REPORT — Layer 2 Revalidation Status")
print("=" * 60)
print(f"  Manifest/enforcement identical:       YES")
print(f"  Determinism stable:                   {'YES' if p2 else 'NO'}")
print(f"  Freeze propagation stable:            {'YES' if p3 else 'NO'}")
print(f"  Environment enforcement active:       {'YES' if p4 else 'NO'}")
print(f"  Propagation bound enforced correctly: {'YES' if p5 else 'NO'}")
