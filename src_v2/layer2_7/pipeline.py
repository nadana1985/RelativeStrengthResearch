"""
LAYER 2.7 INTEGRATION PIPELINE
"""
import numpy as np

from src_v2.layer2_7.core.metrics.quality import compute_quality
from src_v2.layer2_7.artifact.sidecar_builder import build_l2_7_sidecar
from src_v2.layer2_7.artifact.serializer import build_l2_7_artifact_payload, compute_l2_7_content_hash

def run_layer2_7_full(
    symbol: str,
    timestamps: list[int],
    alt_returns: np.ndarray,
    btc_returns: np.ndarray,
    structural_states: list[str],
    l2_6_artifact_sha: str,
    l2_artifact_sha: str,
    l1_artifact_sha: str,
    metric_window_definition: str,
    ddof_definition: int,
    sensitivity_registry_version: str,
    l2_7_code_identity_hash: str,
    environment_fingerprint: str,
    constitution_version: str,
    governance_state: str
) -> tuple[str, str, np.ndarray]:
    
    quality_scores = compute_quality(alt_returns, btc_returns, structural_states)
    
    sidecar = build_l2_7_sidecar(
        l2_6_artifact_sha=l2_6_artifact_sha,
        l2_artifact_sha=l2_artifact_sha,
        l1_artifact_sha=l1_artifact_sha,
        metric_window_definition=metric_window_definition,
        ddof_definition=ddof_definition,
        sensitivity_registry_version=sensitivity_registry_version,
        l2_7_code_identity_hash=l2_7_code_identity_hash,
        environment_fingerprint=environment_fingerprint,
        constitution_version=constitution_version,
        governance_state=governance_state
    )
    
    # ensure no nans in quality payload serialization, replace with None
    clean_quality_scores = [None if np.isnan(q) else float(q) for q in quality_scores]
    
    payload = build_l2_7_artifact_payload(
        symbol=symbol,
        timestamps=timestamps,
        quality_scores=clean_quality_scores,
        sidecar=sidecar
    )
    
    canonical_json, sha256_hex = compute_l2_7_content_hash(payload)
    
    return canonical_json, sha256_hex, quality_scores
