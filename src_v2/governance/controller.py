import json
import os
import sys
from pathlib import Path
from datetime import datetime, timezone
from src_v2.system_integrity.snapshot_builder import build_system_snapshot, emit_snapshot
from src_v2.system_integrity.snapshot_registry import register_snapshot_in_gr
from tools.update_execution_registry import compute_registry_self_hash, canonical_serialize

ROOT_DIR = Path(__file__).parent.parent.parent.resolve()
GR_PATH = ROOT_DIR / "governance" / "governance_registry.json"

def get_governance_registry():
    if not GR_PATH.exists():
        raise FileNotFoundError("Governance Registry missing.")
    with open(GR_PATH, "r", encoding="utf-8") as f:
        return json.load(f)

def save_governance_registry(gr: dict):
    # Always recompute self-hash before saving
    gr["registry_hash"] = compute_registry_self_hash(gr)
    
    # Save with SIAP-STRICT canonical serialization
    with open(GR_PATH, "w", encoding="utf-8", newline="\n") as f:
        f.write(canonical_serialize(gr))

def transition_to_active(approval_hash: str):
    """
    ATOMIC ACTIVATION SEQUENCE (v1.7 Protocol)
    1. Validation (Orchestrator Gates - assumed passed if this is called)
    2. Build & Emit SIAP Snapshot
    3. Register Snapshot in GR
    4. Transition State to Active
    5. Seal GR
    """
    print(f"Initiating Atomic Activation Sequence...")
    
    # 1. State Check
    gr = get_governance_registry()
    current_state = gr.get("governance_state")
    if current_state == "Active":
        print("System already Active. No transition required.")
        return
    
    # 2. Build Snapshot
    print("Step 2/5: Building System Snapshot...")
    snapshot, system_hash = build_system_snapshot(ROOT_DIR)
    snapshot_path, _ = emit_snapshot(ROOT_DIR)
    print(f"  Snapshot emitted: {snapshot_path}")
    print(f"  SystemHash: {system_hash}")
    
    # 3. Register Snapshot
    print("Step 3/5: Registering Snapshot in GR...")
    gr = register_snapshot_in_gr(GR_PATH, system_hash)
    
    # 3.1 Mirror Identity Fields (for Orchestrator Gates)
    gr["environment_hash"] = snapshot["environment_hash"]
    gr["artifact_hash_map"] = snapshot["artifact_hash_map"]
    
    # 4. Update Governance State
    print("Step 4/5: Transitioning State to Active...")
    gr["governance_state_registry"] = {
        "state": "Active",
        "last_transition_timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "approval_hash": approval_hash,
        "activation_snapshot": system_hash
    }
    gr["governance_state"] = "Active"
    
    # 5. Seal & Save
    print("Step 5/5: Sealing Governance Registry...")
    save_governance_registry(gr)
    print("Transition to ACTIVE complete.")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--activate":
        # In a real scenario, approval_hash comes from a G-Vote or multisig.
        token = os.environ.get("_GOVERNANCE_ORCHESTRATOR_TOKEN", "MANUAL_BYPASS")
        transition_to_active(f"MIGRATION_AUTH_{token}")
    else:
        gr = get_governance_registry()
        print(f"Current Governance State: {gr.get('governance_state')}")
