import os
import json
import hashlib
from src_v2.system_integrity.code_hasher import compute_v2_code_hash

def compute_code_identity_hash():
    """Computes a deterministic SHA256 over all .py files in src_v2/"""
    return compute_v2_code_hash("src_v2")

def build_cross_section_input_hash(
    universe_snapshot_version: str,
    freeze_timestamp: str,
    l1_artifact_sha: str,
    l1_freeze_prefix_sha: str,
    l2_artifact_sha: str,
    l2_6_artifact_sha: str,
    l2_6_daily_artifact_sha: str,
    l2_7_artifact_sha: str,
    environment_fingerprint: str,
    constitution_version: str
):
    """
    Cryptographically binds all 14 required structural inputs into the CrossSectionInputHash.
    """
    
    # Fixed formula versions per contract
    ctle_formula_version = "v2.1"
    weight_configuration_version = "v1.0"
    percentile_formula_version = "v1.0"
    tie_break_policy_version = "v1.0"
    sensitivity_registry_version = "v2.0"
    canonical_time_index_definition = "UTC_EOD"
    
    code_identity_hash = compute_code_identity_hash()
    
    payload = {
        "universe_snapshot_version": universe_snapshot_version,
        "freeze_timestamp": freeze_timestamp,
        "l1_artifact_sha": l1_artifact_sha,
        "l1_freeze_prefix_sha": l1_freeze_prefix_sha,
        "l2_artifact_sha": l2_artifact_sha,
        "l2_6_artifact_sha": l2_6_artifact_sha,
        "l2_6_daily_artifact_sha": l2_6_daily_artifact_sha,
        "l2_7_artifact_sha": l2_7_artifact_sha,
        "ctle_formula_version": ctle_formula_version,
        "weight_configuration_version": weight_configuration_version,
        "percentile_formula_version": percentile_formula_version,
        "tie_break_policy_version": tie_break_policy_version,
        "sensitivity_registry_version": sensitivity_registry_version,
        "canonical_time_index_definition": canonical_time_index_definition,
        "code_identity_hash": code_identity_hash,
        "environment_fingerprint": environment_fingerprint,
        "constitution_version": constitution_version
    }
    
    # Deterministic serialization
    serialized = json.dumps(payload, sort_keys=True)
    hash_val = hashlib.sha256(serialized.encode('utf-8')).hexdigest()
    
    return hash_val, payload
