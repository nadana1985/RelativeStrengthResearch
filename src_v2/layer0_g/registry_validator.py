import os
import json
import hashlib
from pathlib import Path
from src_v2.layer0_g.exceptions import GovernanceViolation

def compute_registry_hash(registry: dict) -> str:
    """Computes the canonical SHA256 of the registry dict."""
    temp_reg = registry.copy()
    temp_reg["registry_hash"] = ""
    
    canonical_json = json.dumps(temp_reg, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(canonical_json.encode("utf-8")).hexdigest()

def validate(registry_path: str) -> dict:
    """
    Validates that the governance_registry.json has not been tampered with
    and contains all required fields.
    """
    p = Path(registry_path)
    if not p.exists():
        raise GovernanceViolation(f"Registry missing at {registry_path}")
        
    try:
        with open(p, "r", encoding="utf-8") as f:
            registry = json.load(f)
    except json.JSONDecodeError as e:
        raise GovernanceViolation(f"Registry corruption: {e}")
        
    # 1. Integrity Check
    stored_hash = registry.get("registry_hash")
    if not stored_hash:
        raise GovernanceViolation("Registry missing 'registry_hash' field.")

    computed_hash = compute_registry_hash(registry)
    if computed_hash != stored_hash:
        raise GovernanceViolation(f"Registry Hash Mismatch. Expected: {stored_hash}, Computed: {computed_hash}")

    # 2. Field Presence Check
    required_fields = [
        "constitution_version",
        "execution_registry",
        "stage_registry",
        "freeze_authority",
        "environment_hash",
        "artifact_hash_map"
    ]
    
    # Map from registry file keys to required fields if they differ
    # Based on actual file found:
    # constitution_version_registry -> constitution_version
    # freeze_authority_registry -> freeze_authority
    
    field_mapping = {
        "constitution_version": "constitution_version_registry",
        "freeze_authority": "freeze_authority_registry"
    }
    
    for field in required_fields:
        key = field_mapping.get(field, field)
        if key not in registry:
            raise GovernanceViolation(f"Registry missing required field: {field} (key: {key})")

    return registry
