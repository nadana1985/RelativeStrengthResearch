import os
import json

def _get_project_root():
    return os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))

def get_governance_state():
    """
    Reads the current governance state from the authoritative registry.
    Returns the governance_state_registry sub-dict which contains 'state'.
    """
    root = _get_project_root()
    # The legacy governance_state.json has been superseded by governance_registry.json
    gov_path = os.path.join(root, 'governance', 'governance_registry.json')

    if not os.path.exists(gov_path):
        raise FileNotFoundError(f"Missing governance registry at {gov_path}")

    with open(gov_path, 'r') as f:
        registry = json.load(f)

    # governance_state_registry contains: state, activation_snapshot, approval_hash, ...
    state_meta = registry.get("governance_state_registry", {})
    if not state_meta:
        # Fallback: top-level governance_state string
        state_meta = {"state": registry.get("governance_state", "UNKNOWN")}
    return state_meta

def validate_production_write(is_audit_validated=False):
    """
    Enforces the rules for writing artifacts into the production namespace.
    - If Transitional -> production writes forbidden altogether.
    - If Active -> audit_validated MUST be true.
    """
    execution_mode = os.environ.get("EXECUTION_MODE", "development")
    token = os.environ.get("_GOVERNANCE_ORCHESTRATOR_TOKEN")
    
    if execution_mode == "production" and not token:
        raise PermissionError("GOVERNANCE VIOLATION: Production writes require orchestrator authority.")

    state_meta = get_governance_state()
    gov_state = state_meta.get("state", "UNKNOWN")
    
    if gov_state == "Transitional":
        raise PermissionError("Governance State is Transitional. Production namespace writes are strictly forbidden.")
        
    if gov_state == "Active" and not is_audit_validated:
        raise PermissionError("Governance State is Active but audit_validated=False. Cannot issue unvalidated artifact to production.")
        
    return True
