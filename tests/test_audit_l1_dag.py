import pytest
import os
import json
import sys
from unittest.mock import patch, MagicMock
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.append(str(PROJECT_ROOT))

from contracts.audit.audit_runtime import audit_l1_state_enforcement, audit_artifact_lineage_enforcement

@pytest.fixture
def mock_l1_env(tmp_path):
    root = tmp_path
    
    # Mock Registry
    gov_dir = root / "governance"
    gov_dir.mkdir(parents=True, exist_ok=True)
    gr_path = gov_dir / "governance_registry.json"
    
    # Standard GR structure
    gr_path.write_text(json.dumps({
        "execution_registry": {
            "environment_fingerprint": {"container_sha256": "M0CK_SHA"}
        },
        "freeze_authority_registry": {
            "freeze_timestamp_ms": 1000
        },
        "stage_registry": {
            "LAYER1": {"freeze_timestamp": 1000}
        }
    }))

    # Mock Manifest
    manifest_dir = root / "data" / "governance"
    manifest_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = manifest_dir / "container_manifest.json"
    manifest_path.write_text(json.dumps({
        "image_sha256": "M0CK_SHA"
    }))
    
    # Mock Freeze Ledger
    freeze_dir = manifest_dir / "freeze_ledger"
    freeze_dir.mkdir(exist_ok=True)
    (freeze_dir / "1000.json").write_text("{}")
    
    # Mock Ingest execution module
    src_dir = root / "src"
    src_dir.mkdir(exist_ok=True)
    ingest_path = src_dir / "ingest.py"
    ingest_path.write_text("L1_GOVERNANCE_ENFORCED = True\nL1_TOCTOU_ENFORCED = True\n")
    
    return root, gr_path, manifest_path, freeze_dir, ingest_path


class TestL1AuditDAG:
    
    def test_l1_state_success(self, mock_l1_env):
        root, gr, man, fz, ing = mock_l1_env
        with patch('contracts.audit.audit_runtime.ROOT_DIR', root), \
             patch('contracts.audit.audit_runtime.GOVERNANCE_DIR', root / "data" / "governance"), \
             patch('contracts.audit.audit_runtime.GR_PATH', gr):
            assert audit_l1_state_enforcement() is True

    def test_l1_state_fails_placeholder_manifest(self, mock_l1_env):
        root, gr, man, fz, ing = mock_l1_env
        man.write_text('{"image_sha256": "<PLACEHOLDER>"}')
        with patch('contracts.audit.audit_runtime.ROOT_DIR', root), \
             patch('contracts.audit.audit_runtime.GOVERNANCE_DIR', root / "data" / "governance"), \
             patch('contracts.audit.audit_runtime.GR_PATH', gr):
            assert audit_l1_state_enforcement() is False
            
    def test_l1_state_fails_sha_mismatch(self, mock_l1_env):
        root, gr, man, fz, ing = mock_l1_env
        # Break match in GR
        with open(gr, 'r') as f:
            data = json.load(f)
        data["execution_registry"]["environment_fingerprint"]["container_sha256"] = "DIFFERENT_SHA"
        with open(gr, 'w') as f:
            json.dump(data, f)
            
        with patch('contracts.audit.audit_runtime.ROOT_DIR', root), \
             patch('contracts.audit.audit_runtime.GOVERNANCE_DIR', root / "data" / "governance"), \
             patch('contracts.audit.audit_runtime.GR_PATH', gr):
            assert audit_l1_state_enforcement() is False

    def test_l1_state_fails_missing_ingestion_flag(self, mock_l1_env):
        root, gr, man, fz, ing = mock_l1_env
        # Mutate flag
        ing.write_text("L1_GOVERNANCE_ENFORCED = False\nL1_TOCTOU_ENFORCED = True\n")
        with patch('contracts.audit.audit_runtime.ROOT_DIR', root), \
             patch('contracts.audit.audit_runtime.GOVERNANCE_DIR', root / "data" / "governance"), \
             patch('contracts.audit.audit_runtime.GR_PATH', gr):
            assert audit_l1_state_enforcement() is False
            
    def test_l1_state_fails_epoch_mismatch(self, mock_l1_env):
        root, gr, man, fz, ing = mock_l1_env
        # Advance freeze ledger but not active pointer
        (fz / "2000.json").write_text("{}")
        with patch('contracts.audit.audit_runtime.ROOT_DIR', root), \
             patch('contracts.audit.audit_runtime.GOVERNANCE_DIR', root / "data" / "governance"), \
             patch('contracts.audit.audit_runtime.GR_PATH', gr):
            assert audit_l1_state_enforcement() is False

    @patch("contracts.audit.audit_runtime.compute_global_dag_identity")
    def test_artifact_lineage_enforcement_fail_mismatch(self, mock_dag_id, mock_l1_env):
        mock_dag_id.return_value = "VALID_DAG"
        root, gr, man, fz, ing = mock_l1_env
        
        derived = root / "data" / "derived"
        l2 = derived / "layer2"
        l2.mkdir(parents=True)
        (l2 / "ETH_vs_BTC.json").write_text(json.dumps({
            "_lineage": {"dag_identity_hash": "INVALID_DAG"}
        }))
        
        with patch('contracts.audit.audit_runtime.DERIVED_DIR', derived):
            assert audit_artifact_lineage_enforcement() is False

    @patch("contracts.audit.audit_runtime.compute_global_dag_identity")
    def test_artifact_lineage_enforcement_missing(self, mock_dag_id, mock_l1_env):
        mock_dag_id.return_value = "VALID_DAG"
        root, gr, man, fz, ing = mock_l1_env
        
        derived = root / "data" / "derived"
        l2 = derived / "layer2"
        l2.mkdir(parents=True)
        (l2 / "ETH_vs_BTC.json").write_text(json.dumps({
            "metrics": "no lineage obj"
        }))
        
        with patch('contracts.audit.audit_runtime.DERIVED_DIR', derived):
            assert audit_artifact_lineage_enforcement() is False
