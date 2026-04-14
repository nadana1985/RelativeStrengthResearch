import sys
import os
import random

sys.path.insert(0, os.path.abspath("src_v2"))
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"

import numpy as np
from layer2.pipeline import run_layer2_full
from layer2.enforcement.exceptions import ConstitutionalViolation

req_py = f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
req_np = np.__version__

# Base data
alt_t = [(1, 10.0), (2, 10.5), (3, 11.0), (4, 10.8), (5, 12.0)]
btc_t = [(1, 100.0), (2, 101.0), (3, 102.0), (4, 105.0), (5, 110.0)]
freeze = 4

gov = {
    "symbol": "ETH",
    "constitution_version": "v1.0",
    "environment_fingerprint": "abc123",
    "code_identity_hash": "def456",
    "execution_registry_hash": "ghi789",
    "dag_identity_hash": "jkl012",
}

def run_full():
    return run_layer2_full(
        symbol=gov["symbol"],
        alt_series=alt_t.copy(),
        btc_series=btc_t.copy(),
        freeze_timestamp=freeze,
        constitution_version=gov["constitution_version"],
        environment_fingerprint=gov["environment_fingerprint"],
        code_identity_hash=gov["code_identity_hash"],
        execution_registry_hash=gov["execution_registry_hash"],
        dag_identity_hash=gov["dag_identity_hash"],
        required_python_version=req_py,
        required_numpy_version=req_np
    )

# ---------------------------------------------------------------
print("🧪 Test 1 — Determinism")
json1, hash1 = run_full()
json2, hash2 = run_full()
assert json1 == json2, "JSON mismatch"
assert hash1 == hash2, "Hash mismatch"
print("   PASS")

# ---------------------------------------------------------------
print("🧪 Test 2 — Freeze Stability")
alt_future = alt_t + [(6, 15.0), (7, 16.0)]
btc_future = btc_t + [(6, 115.0), (7, 120.0)]
json3, hash3 = run_layer2_full(
    symbol=gov["symbol"],
    alt_series=alt_future,
    btc_series=btc_future,
    freeze_timestamp=freeze,
    constitution_version=gov["constitution_version"],
    environment_fingerprint=gov["environment_fingerprint"],
    code_identity_hash=gov["code_identity_hash"],
    execution_registry_hash=gov["execution_registry_hash"],
    dag_identity_hash=gov["dag_identity_hash"],
    required_python_version=req_py,
    required_numpy_version=req_np
)
assert json1 == json3, "Freeze stability JSON mismatch"
assert hash1 == hash3, "Freeze stability hash mismatch"
print("   PASS")

# ---------------------------------------------------------------
print("🧪 Test 3 — Cross-Asset Isolation")
alt_other = [(1, 5.0), (2, 5.5), (3, 6.0), (4, 5.8), (5, 6.0)]
json4, hash4 = run_layer2_full(
    symbol="SOL",
    alt_series=alt_other,
    btc_series=btc_t.copy(),
    freeze_timestamp=freeze,
    constitution_version=gov["constitution_version"],
    environment_fingerprint=gov["environment_fingerprint"],
    code_identity_hash=gov["code_identity_hash"],
    execution_registry_hash=gov["execution_registry_hash"],
    dag_identity_hash=gov["dag_identity_hash"],
    required_python_version=req_py,
    required_numpy_version=req_np
)
assert hash4 != hash1, "Cross-asset should differ"
# Re-run original to confirm no side effects
json5, hash5 = run_full()
assert hash5 == hash1, "Original hash mutated after cross-asset run"
print("   PASS")

# ---------------------------------------------------------------
print("🧪 Test 4 — Environment Guard")
try:
    run_layer2_full(
        symbol=gov["symbol"],
        alt_series=alt_t.copy(),
        btc_series=btc_t.copy(),
        freeze_timestamp=freeze,
        constitution_version=gov["constitution_version"],
        environment_fingerprint=gov["environment_fingerprint"],
        code_identity_hash=gov["code_identity_hash"],
        execution_registry_hash=gov["execution_registry_hash"],
        dag_identity_hash=gov["dag_identity_hash"],
        required_python_version=req_py,
        required_numpy_version="0.0.0"
    )
    print("   FAIL: Should have raised exception.")
    sys.exit(1)
except ConstitutionalViolation:
    print("   PASS")

# ---------------------------------------------------------------
print("🧪 Test 5 — SHA Stability (save hash for interpreter restart)")
# Write hash to temp file for cross-process comparison
hash_file = "test_sha_stability_hash.txt"
if os.path.exists(hash_file):
    with open(hash_file, "r") as f:
        previous_hash = f.read().strip()
    assert hash1 == previous_hash, f"SHA changed across interpreter restart! prev={previous_hash} curr={hash1}"
    os.remove(hash_file)
    print("   PASS (cross-restart verified)")
else:
    with open(hash_file, "w") as f:
        f.write(hash1)
    print(f"   Hash written: {hash1}")
    print("   Re-run this script to verify cross-restart stability.")

print()
print("All tests complete.")
print(f"Canonical hash: {hash1}")
