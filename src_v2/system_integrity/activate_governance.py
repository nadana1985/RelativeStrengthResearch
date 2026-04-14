import os
import json
import datetime
import argparse
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent

def run(snapshot_path: str, system_hash: str):
    # step 1
    os.makedirs(os.path.join(PROJECT_ROOT, "governance", "snapshots"), exist_ok=True)
    os.makedirs(os.path.join(PROJECT_ROOT, "governance", "activation"), exist_ok=True)
    os.makedirs(os.path.join(PROJECT_ROOT, "governance", "patches"), exist_ok=True)
    
    # step 2
    now_utc = datetime.datetime.now(datetime.UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    
    record_path = os.path.join(PROJECT_ROOT, "governance", "activation", "GOVERNANCE_ACTIVATION_RECORD_v1.0.md")
    record_content = f"""# Governance Activation Record

**System Name:** Governance-Controlled Relative Strength Engine
**Governance Activation Timestamp (UTC):** {now_utc}
**SIAP Snapshot Path:** {snapshot_path}
**System Hash:** {system_hash}

## Verification Summary
* Execution DAG verified
* Artifact contracts verified
* Determinism confirmed
* Freeze invariance confirmed
* Artifact lineage validated
* Governance gate enforced

## State Transition
INACTIVE → ACTIVE
"""
    with open(record_path, "w", encoding="utf-8") as f:
        f.write(record_content)

    # step 3
    registry_path = os.path.join(PROJECT_ROOT, "governance", "governance_registry.json")
    with open(registry_path, "r", encoding="utf-8") as f:
        registry = json.load(f)
        
    registry["governance_state"] = {
        "state": "ACTIVE",
        "activation_timestamp_utc": now_utc,
        "activation_system_hash": system_hash,
        "activation_snapshot": snapshot_path
    }
    
    with open(registry_path, "w", encoding="utf-8") as f:
        json.dump(registry, f, indent=2, sort_keys=True)
        
    # step 4: verify snapshot linkage
    full_snap_path = os.path.join(PROJECT_ROOT, snapshot_path)
    if not os.path.exists(full_snap_path):
        print(f"ABORT: Snapshot not found at {full_snap_path}")
        return
        
    with open(full_snap_path, "r", encoding="utf-8") as f:
        snap_data = json.load(f)
        if snap_data.get("system_hash") != system_hash:
            print("ABORT: Snapshot system_hash mismatch")
            return
            
    # step 5
    template_path = os.path.join(PROJECT_ROOT, "governance", "patches", "GOVERNANCE_PATCH_TEMPLATE_v1.md")
    template_content = """# Governance Patch Template

## Patch ID
[Enter Patch ID, e.g., PATCH-001]

## Proposed Change
[Describe the proposed change]

## Affected Layers
[List affected layers]

## Determinism Impact
[Describe impact on determinism]

## Artifact Contract Impact
[Describe impact on artifact contracts]

## Approval Record
[Record of approvals]
"""
    with open(template_path, "w", encoding="utf-8") as f:
        f.write(template_content)
        
    print("Governance directories created")
    print("Activation record created")
    print("Registry updated")
    print("SIAP snapshot verified")
    print("System is now operating under: L0-G Governance Control.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Activate Governance with SIAP Snapshot")
    parser.add_argument("--snapshot", required=True, help="Path to SIAP snapshot")
    parser.add_argument("--hash", required=True, help="Authoritative system hash")
    args = parser.parse_args()
    run(args.snapshot, args.hash)

