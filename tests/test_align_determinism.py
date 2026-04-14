import numpy as np
import random
import sys
import os

sys.path.insert(0, os.path.abspath("src_v2"))

from layer2.runtime.align import align_series

# Base series
alt_base = [(1000, 1.5), (1001, 1.6), (1005, 1.4), (1010, 2.0), (1020, 2.1)]
btc_base = [(999, 10.0), (1000, 10.5), (1001, 11.0), (1005, 10.8), (1010, 12.0), (1020, 12.5), (1025, 13.0)]

# Run 1: Ordered
t1, a1, b1 = align_series(alt_base.copy(), btc_base.copy())

# Run 2: Shuffled heavily
alt_shuffled = alt_base.copy()
btc_shuffled = btc_base.copy()
random.seed(42)
random.shuffle(alt_shuffled)
random.shuffle(btc_shuffled)

t2, a2, b2 = align_series(alt_shuffled, btc_shuffled)

assert np.array_equal(t1, t2), "Timestamp array determinism failed!"
assert np.array_equal(a1, a2), "Alt array determinism failed!"
assert np.array_equal(b1, b2), "BTC array determinism failed!"

print("Determinism check passed successfully!")
print("T1:", t1)
print("A1:", a1)
print("B1:", b1)
