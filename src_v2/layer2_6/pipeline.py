"""
LAYER 2.6 INTEGRATION PIPELINE
"""
import numpy as np

from src_v2.layer2_6.core.state_machine import compute_structural_state
from src_v2.layer2_6.core.transition_matrix import MATRIX_HASH
from src_v2.layer2_6.artifact.sidecar_builder import build_l2_6_sidecar
from src_v2.layer2_6.artifact.serializer import build_l2_6_artifact_payload, compute_l2_6_content_hash

def run_layer2_6_numeric(
    timestamps: np.ndarray,
    events: np.ndarray,
):
    states = compute_structural_state(events)
    return states

def run_layer2_6_full(
    symbol: str,
    timestamps: list[int],
    events: list[str],
    l2_artifact_sha: str,
    l1_artifact_sha: str,
    transition_rules_version: str,
    l2_6_code_identity_hash: str,
    environment_fingerprint: str,
    constitution_version: str,
    governance_state: str
) -> tuple[str, str, np.ndarray]:
    
    events_np = np.array(events)
    states = compute_structural_state(events_np)
    
    sidecar = build_l2_6_sidecar(
        l2_artifact_sha=l2_artifact_sha,
        l1_artifact_sha=l1_artifact_sha,
        structural_matrix_hash=MATRIX_HASH,
        transition_rules_version=transition_rules_version,
        l2_6_code_identity_hash=l2_6_code_identity_hash,
        environment_fingerprint=environment_fingerprint,
        constitution_version=constitution_version,
        governance_state=governance_state
    )
    
    payload = build_l2_6_artifact_payload(
        symbol=symbol,
        timestamps=timestamps,
        structural_states=states.tolist(),
        sidecar=sidecar
    )
    
    canonical_json, sha256_hex = compute_l2_6_content_hash(payload)
    
    return canonical_json, sha256_hex, states
