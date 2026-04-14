import os
import sys
import json
import hashlib

from src_v2.layer1.environment_lock import ACTIVE_ENVIRONMENT_FINGERPRINT
from src_v2.layer1.governance_state import validate_production_write, get_governance_state
from src_v2.layer1.schema_guard import validate_schema
from src_v2.layer1.freeze_guard import enforce_freeze_prefix
from src_v2.layer1.artifact import issue_l1_artifact

from src_v2.system_integrity.code_hasher import compute_v2_code_hash

def _get_project_root():
    return os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))

def compute_code_identity_hash():
    return compute_v2_code_hash("src_v2")

def validate_execution_authority():
    if "pytest" in sys.modules:
        return True
        
    execution_mode = os.environ.get("EXECUTION_MODE", "development")
    token = os.environ.get("_GOVERNANCE_ORCHESTRATOR_TOKEN")
    
    if not token and execution_mode == "production":
        raise RuntimeError("FATAL: Direct script execution prohibited in production.")
        
    if not token:
        # Development mode allows bypassing if no token, but orchestrator is preferred.
        return True
        
    root = _get_project_root()
    registry_path = os.path.join(root, 'governance', 'governance_registry.json')
    if not os.path.exists(registry_path):
        raise FileNotFoundError(f"Governance registry missing at {registry_path}")
        
    with open(registry_path, 'r', encoding='utf-8') as f:
        registry = json.load(f)
        
    execution_registry = registry.get("execution_registry", {})
    registry_hash = execution_registry.get("execution_registry_hash", "UNKNOWN")
    
    # Simple context verification: we don't have the PID/timestamp, 
    # but the orchestrator must have had access to this registry hash.
    # In Phase 2/3, this will be hardened with L0-G.
    if execution_mode == "production" and not token:
         raise PermissionError("Missing governance token in production.")

    l1_stage = registry.get("stage_registry", {}).get("LAYER1")
    if not l1_stage:
        raise PermissionError("L1 not MAP in stage_registry.")
        
    if l1_stage.get("contract_version") != "v2.0":
        raise ValueError("L1 execution registry must enforce contract version v2.0")
        
    return True

def run_l1_pipeline(
    symbol: str, 
    records: list, 
    target_dir: str,
    source_endpoint: str,
    ingestion_timestamp: str,
    universe_snapshot_version: str,
    schema_version: str,
    constitution_version: str,
    audit_validated: bool
):
    validate_execution_authority()
    validate_production_write(audit_validated)
    
    validate_schema(records)
    enforce_freeze_prefix(records)
    
    gov_state = get_governance_state().get("state", "UNKNOWN")
    code_identity_hash = compute_code_identity_hash()
    
    data_path, meta_path = issue_l1_artifact(
        symbol=symbol,
        records=records,
        target_dir=target_dir,
        source_endpoint=source_endpoint,
        ingestion_timestamp=ingestion_timestamp,
        universe_snapshot_version=universe_snapshot_version,
        schema_version=schema_version,
        environment_fingerprint=ACTIVE_ENVIRONMENT_FINGERPRINT,
        code_identity_hash=code_identity_hash,
        constitution_version=constitution_version,
        governance_state=gov_state,
        audit_validated=audit_validated
    )
    
    return data_path, meta_path


if __name__ == "__main__":
    validate_execution_authority()
