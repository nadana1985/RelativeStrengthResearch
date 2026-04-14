import sys
import os
sys.path.insert(0, os.path.abspath("src_v2"))
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"

import numpy as np
from layer2.core.rs_math import compute_rs

# Use the exact same data that the pipeline would truncate to
alt = np.array([10.0, 10.5, 11.0, 10.8], dtype=np.float64)
btc = np.array([100.0, 101.0, 102.0, 105.0], dtype=np.float64)
rs = compute_rs(alt, btc)

R = alt / btc
actual = np.sum(rs)
expected = np.log(R[-1] / R[0])
diff = abs(actual - expected)
eps = np.finfo(np.float64).eps
N = rs.shape[0]

print(f"N = {N}")
print(f"eps = {eps}")
print(f"|expected| = {abs(expected)}")
print(f"|diff| = {diff}")
print()

for mult_name, mult in [("N", N), ("4N+2", 4*N+2), ("8N", 8*N), ("N^2", N*N), ("100N", 100*N)]:
    b = mult * eps * abs(expected)
    print(f"  {mult_name:>6} * eps * |exp| = {b:.4e}  {'PASS' if diff <= b else 'FAIL'}  (mult={mult})")

print()
print(f"diff / (eps * |expected|) = {diff / (eps * abs(expected)):.1f}")
print(f"That means we need multiplier > {diff / (eps * abs(expected)):.0f}")
