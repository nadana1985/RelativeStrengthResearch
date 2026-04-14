import sys
import os
sys.path.insert(0, os.path.abspath("src_v2"))
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
import numpy as np

alt = np.array([10.0, 10.5, 11.0, 10.8], dtype=np.float64)
btc = np.array([100.0, 101.0, 102.0, 105.0], dtype=np.float64)

R = alt / btc
rs = np.log(R[1:] / R[:-1])

s = np.sum(rs)
e = np.log(R[-1] / R[0])

print(f"sum(rs)        = {s!r}")
print(f"log(R[-1]/R[0])= {e!r}")
print(f"exact equal    = {s == e}")
print(f"diff           = {s - e}")
