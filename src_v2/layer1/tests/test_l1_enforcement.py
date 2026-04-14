import os
import sys
import json
import pytest
import shutil
import platform
import hashlib

from src_v2.layer1.orchestrator_entry import run_l1_pipeline, validate_execution_authority
from src_v2.layer1.schema_guard import validate_schema
from src_v2.layer1.governance_state import validate_production_write
from src_v2.layer1.artifact import issue_l1_artifact, compute_artifact_sha256
from src_v2.layer1.namespace_guard import check_sidecar_exists

def generate_valid_record():
    return {
        "open_time": 1499040000000,
        "open": "0.01633332",
        "high": "0.80000000",
        "low": "0.01575800",
        "close": "0.01577100",
        "volume": "14529.10770000",
        "close_time": 1499126399999,
        "quote_asset_volume": "243.08153406",
        "number_of_trades": 12,
        "taker_buy_base_asset_volume": "100.0",
        "taker_buy_quote_asset_volume": "50.0",
        "ignore": "0"
    }

def test_l1_direct_script_execution_blocked(monkeypatch):
    monkeypatch.delenv("_GOVERNANCE_ORCHESTRATOR_TOKEN", raising=False)
    # the pytest module bypass is active in our logic, so we temporarily patch sys.modules inside the test
    original_pytest = sys.modules.pop("pytest", None)
    try:
        with pytest.raises(PermissionError, match="Direct script execution prohibited"):
            validate_execution_authority()
    finally:
        if original_pytest:
            sys.modules["pytest"] = original_pytest

def test_l1_schema_drift():
    record = generate_valid_record()
    record.pop("ignore")  # missing field
    with pytest.raises(ValueError, match="Schema drift"):
        validate_schema([record])
        
    record = generate_valid_record()
    record["unknown_field"] = "123"
    with pytest.raises(ValueError, match="Schema drift: Unknown fields"):
        validate_schema([record])
        
    record = generate_valid_record()
    # change order
    keys = list(record.keys())
    keys[0], keys[1] = keys[1], keys[0]
    out_of_order = {k: record[k] for k in keys}
    with pytest.raises(ValueError, match="Schema drift: Field ordering mismatch"):
        validate_schema([out_of_order])

def test_l1_null_injection():
    record = generate_valid_record()
    record["open"] = None
    with pytest.raises(ValueError, match="Null coercion error"):
        validate_schema([record])

def test_l1_transitional_state_write():
    # Attempting to write a valid record with audit_validated=False and transitional state
    # Wait, transitional strictly forbids output to production namespace via the orchestrator.
    # Our code blocks transitional completely from production artifacts.
    with pytest.raises(PermissionError, match="Transitional state blocks production namespace writes"):
        validate_production_write(is_audit_validated=False)

def test_l1_environment_drift(monkeypatch):
    from src_v2.layer1 import environment_lock
    # Mock platform.machine to force a drift
    monkeypatch.setattr(platform, "machine", lambda: "FAKE_ARCH_999")
    with pytest.raises(RuntimeError, match="Environment Lock Violation"):
        environment_lock.enforce_environment()

def test_l1_artifact_sidecar_and_overwrite(tmp_path):
    target = os.path.join(tmp_path, "prod_raw")
    records = [generate_valid_record()]
    
    data_path, meta_path = issue_l1_artifact(
        records=records,
        target_dir=target,
        source_endpoint="binance:klines",
        ingestion_timestamp="2026",
        universe_snapshot_version="v1.0",
        schema_version="v1.0",
        environment_fingerprint="MOCK",
        code_identity_hash="MOCK",
        constitution_version="v1.5",
        governance_state="Active",
        audit_validated=True
    )
    
    # Verify sidecar mandatory
    assert check_sidecar_exists(data_path) is True
    
    # Overwrite attempt with IDENTICAL SHA should succeed or bypass silently
    issue_l1_artifact(
        records=records,
        target_dir=target,
        source_endpoint="binance:klines",
        ingestion_timestamp="2026",
        universe_snapshot_version="v1.0",
        schema_version="v1.0",
        environment_fingerprint="MOCK",
        code_identity_hash="MOCK",
        constitution_version="v1.5",
        governance_state="Active",
        audit_validated=True
    )
    
    # Overwrite attempt with DIFFERENT record onto same filename (malicious spoof)
    bad_records = [generate_valid_record()]
    bad_records[0]["high"] = "999.0"
    
    # Mocking the fake SHA to be the same to simulate an overwrite on that explicit filename
    real_sha = compute_artifact_sha256(records)
    fake_sha = compute_artifact_sha256(bad_records)
    
    # Replace the existing file contents
    with open(data_path, "w") as f:
        json.dump(bad_records, f)
        
    # Attempt to write the original identical SHA will now detect that the underlying file has fake_sha
    with pytest.raises(FileExistsError, match="Namespace overwrite blocked"):
        issue_l1_artifact(
            records=records,
            target_dir=target,
            source_endpoint="binance:klines",
            ingestion_timestamp="2026",
            universe_snapshot_version="v1.0",
            schema_version="v1.0",
            environment_fingerprint="MOCK",
            code_identity_hash="MOCK",
            constitution_version="v1.5",
            governance_state="Active",
            audit_validated=True
        )

def test_l1_freeze_repaint(monkeypatch, tmp_path):
    # Mock registry
    fake_registry = {
        "freeze_timestamp": "1499040000000",
        "prefix_sha256": "EXPECTED_MOCK_SHA"
    }
    
    import src_v2.layer1.freeze_guard
    monkeypatch.setattr(src_v2.layer1.freeze_guard, "get_freeze_registry", lambda: fake_registry)
    
    records = [generate_valid_record()]
    
    with pytest.raises(ValueError, match="FREEZE REPAINT DETECTED"):
        src_v2.layer1.freeze_guard.enforce_freeze_prefix(records)
