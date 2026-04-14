"""
LAYER 2 INTEGRATION PIPELINE
"""

import numpy as np
from src_v2.layer2.runtime.environment_guard import validate_environment
from src_v2.layer2.runtime.align import align_series
from src_v2.layer2.runtime.freeze_guard import apply_freeze
from src_v2.layer2.core.rs_math import compute_rs
from src_v2.layer2.enforcement.invariant_runner import run_all_invariants
from src_v2.layer2.artifact.sidecar_builder import build_l2_sidecar
from src_v2.layer2.artifact.serializer import build_l2_artifact_payload
from src_v2.layer2.artifact.content_address import compute_content_hash

def run_layer2_numeric(
    alt_series: list[tuple[int, float]],
    btc_series: list[tuple[int, float]],
    freeze_timestamp: int,
    required_python_version: str,
    required_numpy_version: str
) -> tuple[np.ndarray, np.ndarray]:
    
    # 1. validate_environment()
    validate_environment(required_python_version, required_numpy_version)
    
    # 2. align_series()
    timestamps, alt_array, btc_array = align_series(alt_series, btc_series)
    
    # 3. apply_freeze()
    truncated_timestamps, truncated_alt, truncated_btc = apply_freeze(
        timestamps, alt_array, btc_array, freeze_timestamp
    )
    
    # 4. compute_rs()
    rs = compute_rs(truncated_alt, truncated_btc)
    
    # 5. run_all_invariants()
    run_all_invariants(truncated_alt, truncated_btc, rs)
    
    return truncated_timestamps, rs

def run_layer2_full(
    symbol: str,
    alt_series: list[tuple[int, float]],
    btc_series: list[tuple[int, float]],
    l1_artifact_sha: str,
    l1_freeze_prefix_sha: str,
    l1_schema_version: str,
    l1_universe_snapshot_version: str,
    l1_environment_fingerprint: str,
    freeze_timestamp: int,
    constitution_version: str,
    governance_state: str,
    environment_fingerprint: str,
    code_identity_hash: str,
    execution_registry_hash: str,
    dag_identity_hash: str,
    required_python_version: str,
    required_numpy_version: str
) -> tuple[str, str]:

    # 1. validate_environment()
    validate_environment(required_python_version, required_numpy_version)

    # 2. align_series()
    timestamps, alt_array, btc_array = align_series(alt_series, btc_series)

    # 3. apply_freeze()
    truncated_timestamps, truncated_alt, truncated_btc = apply_freeze(
        timestamps, alt_array, btc_array, freeze_timestamp
    )

    # 4. compute_rs()
    rs = compute_rs(truncated_alt, truncated_btc)

    # 5. run_all_invariants()
    run_all_invariants(truncated_alt, truncated_btc, rs)

    # 6. build_l2_sidecar()
    sidecar = build_l2_sidecar(
        l1_artifact_sha=l1_artifact_sha,
        l1_freeze_prefix_sha=l1_freeze_prefix_sha,
        l1_schema_version=l1_schema_version,
        l1_universe_snapshot_version=l1_universe_snapshot_version,
        l1_environment_fingerprint=l1_environment_fingerprint,
        constitution_version=constitution_version,
        governance_state=governance_state,
        freeze_timestamp=freeze_timestamp,
        environment_fingerprint=environment_fingerprint,
        code_identity_hash=code_identity_hash,
        execution_registry_hash=execution_registry_hash,
        dag_identity_hash=dag_identity_hash
    )

    # 7. build_l2_artifact_payload()
    payload = build_l2_artifact_payload(
        symbol=symbol,
        timestamps=truncated_timestamps,
        rs=rs,
        sidecar=sidecar
    )

    # 8. compute_content_hash()
    canonical_json, sha256_hex = compute_content_hash(payload)

    return canonical_json, sha256_hex

