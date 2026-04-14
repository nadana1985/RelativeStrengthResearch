import pytest
import os
import json
import hashlib
from pathlib import Path
from datetime import datetime, timezone
from src_v2.system_integrity.snapshot_builder import build_system_snapshot, emit_snapshot, canonical_serialize, compute_sha256
from src_v2.system_integrity.snapshot_validator import validate_snapshot_integrity, verify_snapshot_alignment

@pytest.fixture
def mock_gr(tmp_path):
    gr_dir = tmp_path / "governance"
    gr_dir.mkdir()
    gr_path = gr_dir / "governance_registry.json"
    
    gr = {
        "constitution_version_registry": "v1.7",
        "registry_hash": "MOCK_REG_HASH",
        "execution_registry": {
            "version": "v2.1",
            "environment_fingerprint": {
                "os": "Windows",
                "python": "3.13"
            }
        },
        "stage_registry": {
            "LAYER1": {"sha256": "hash1"},
            "LAYER5": {"sha256": "hash5"}
        },
        "freeze_authority_registry": {
            "freeze_timestamp_ms": 1735689600000 # 2025-01-01T00:00:00Z
        }
    }
    
    with open(gr_path, "w", encoding="utf-8") as f:
        json.dump(gr, f)
        
    return tmp_path, gr

def test_siap_snapshot_schema_and_ordering(mock_gr):
    root_dir, gr = mock_gr
    snapshot, system_hash = build_system_snapshot(root_dir)
    
    # 1. Field Presence
    expected_fields = [
        "constitution_version", "pipeline_version", "registry_hash",
        "environment_hash", "execution_registry_hash", "freeze_timestamp",
        "artifact_hash_map", "snapshot_time", "system_hash"
    ]
    for field in expected_fields:
        assert field in snapshot
        
    # 2. Field Ordering (Deterministic construction check)
    # Note: Python dicts preserve insertion order in 3.7+
    fields = list(snapshot.keys())
    assert fields[0] == "constitution_version"
    assert fields[-1] == "system_hash"
    
    # 3. Dual-format Freeze Timestamp
    assert snapshot["freeze_timestamp"]["ms"] == 1735689600000
    assert snapshot["freeze_timestamp"]["iso"] == "2025-01-01T00:00:00Z"
    
    # 4. Artifact Hash Map Population
    assert snapshot["artifact_hash_map"]["LAYER1"] == "hash1"
    assert snapshot["artifact_hash_map"]["LAYER5"] == "hash5"

def test_siap_canonical_serialization(mock_gr):
    _, _ = mock_gr
    obj = {"b": 2, "a": 1}
    # Should be sorted: {"a":1,"b":2}
    canonical = canonical_serialize(obj)
    assert canonical == '{"a":1,"b":2}'

def test_siap_non_recursive_hashing(mock_gr):
    root_dir, _ = mock_gr
    snapshot, system_hash = build_system_snapshot(root_dir)
    
    # Re-verify by popping system_hash
    payload = snapshot.copy()
    payload.pop("system_hash")
    
    recomputed = compute_sha256(canonical_serialize(payload))
    assert recomputed == system_hash
    assert recomputed == snapshot["system_hash"]

def test_siap_isolated_execution_registry_hash(mock_gr):
    root_dir, gr = mock_gr
    snapshot, system_hash = build_system_snapshot(root_dir)
    
    ex_reg = gr["execution_registry"]
    expected_ex_hash = compute_sha256(canonical_serialize(ex_reg))
    assert snapshot["execution_registry_hash"] == expected_ex_hash

def test_siap_emit_and_validate(mock_gr):
    root_dir, gr = mock_gr
    path, system_hash = emit_snapshot(root_dir)
    
    assert "siap_snapshot__" in path.name
    assert system_hash in path.name
    
    # Validate integrity
    snap, s_hash = validate_snapshot_integrity(path)
    assert s_hash == system_hash
    
    # Verify alignment
    assert verify_snapshot_alignment(snap, gr)
