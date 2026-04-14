import sys
import os
import random
import numpy as np

sys.path.insert(0, os.path.abspath("src_v2"))

from src_v2.layer2.pipeline import run_layer2_numeric
from src_v2.layer2.enforcement.exceptions import ConstitutionalViolation

req_py = f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
req_np = np.__version__

os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"

# Base
alt_t = [(1, 10.0), (2, 10.5), (3, 11.0), (4, 10.8), (5, 12.0)]
btc_t = [(1, 100.0), (2, 101.0), (3, 102.0), (4, 105.0), (5, 110.0)]
freeze = 4

print("Running 1️⃣ Determinism Test")
t1, rs1 = run_layer2_numeric(alt_t.copy(), btc_t.copy(), freeze, req_py, req_np)

a2 = alt_t.copy()
b2 = btc_t.copy()
random.shuffle(a2)
random.shuffle(b2)
t2, rs2 = run_layer2_numeric(a2, b2, freeze, req_py, req_np)

assert len(rs1) > 0
assert len(rs1) == len(t1)
assert np.array_equal(t1, t2)
assert np.array_equal(rs1, rs2)
print("1️⃣ PASS")

print("Running 2️⃣ Freeze Stability Test")
alt_future = alt_t + [(6, 15.0), (7, 16.0)]
btc_future = btc_t + [(6, 115.0), (7, 120.0)]

t3, rs3 = run_layer2_numeric(alt_future, btc_future, freeze, req_py, req_np)
assert len(rs1) == len(rs3)
assert np.array_equal(t1, t3)
assert np.array_equal(rs1, rs3)
print("2️⃣ PASS")

print("Running 3️⃣ Cross-Asset Isolation Test")
alt_other = [(1, 5.0), (2, 5.5), (3, 6.0), (4, 5.8), (5, 6.0)]
t4, rs4 = run_layer2_numeric(alt_other, btc_t.copy(), freeze, req_py, req_np)
assert not np.array_equal(rs1, rs4) # Ensure it computed something else
# Rerunning original untouched memory ensures it has no side effects stored
t5, rs5 = run_layer2_numeric(alt_t.copy(), btc_t.copy(), freeze, req_py, req_np)
assert np.array_equal(rs1, rs5)
print("3️⃣ PASS")

print("Running 4️⃣ Environment Guard Test")
try:
    run_layer2_numeric(alt_t, btc_t, freeze, req_py, "0.0.0")
    print("4️⃣ FAIL: Should have raised exception.")
    sys.exit(1)
except ConstitutionalViolation:
    print("4️⃣ PASS")

print("Running 5️⃣ RS Integrity Test")
t6, rs6 = run_layer2_numeric(alt_t.copy(), btc_t.copy(), freeze, req_py, req_np)
assert len(rs6) > 0
assert len(rs6) == len(t6)
if np.any(np.isfinite(rs6)):
    assert np.nanmax(rs6) < 1e3
print("5️⃣ PASS")

print("\nAll mandatory constitutional validations PASSED!")
