import os
import json

def _get_project_root():
    return os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))

def get_governance_state():
    root = _get_project_root()
    gr_path = os.path.join(root, 'governance', 'governance_registry.json')
    if not os.path.exists(gr_path):
        raise FileNotFoundError("Missing governance_registry.json")
    with open(gr_path, 'r') as f:
        gr = json.load(f)
        return gr.get("governance_state_registry", {})

def validate_production_write(is_audit_validated: bool):
    execution_mode = os.environ.get("EXECUTION_MODE", "development")
    token = os.environ.get("_GOVERNANCE_ORCHESTRATOR_TOKEN")
    
    if execution_mode == "production" and not token:
        raise PermissionError("GOVERNANCE VIOLATION: Production writes require orchestrator authority.")

    state_meta = get_governance_state()
    state = state_meta.get("state", "UNKNOWN")
    
    if state == "Transitional":
        raise PermissionError("Transitional state blocks production namespace writes.")
    if state == "Active" and not is_audit_validated:
        raise PermissionError("Active state requires audit_validated=True for production.")
    
    return True
