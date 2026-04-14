import os
import sys
import json
import time
import hashlib
import platform

def emit_incident_and_halt(reason: str, stage: str = "UNKNOWN", registry_hash: str = "UNKNOWN", 
                           environment_hash: str = "UNKNOWN", artifact_hashes: dict = None):
    """
    Log a governance incident to a JSON file and perform a hard exit.
    This is the final terminal action of the L0-G sovereign gate.
    """
    # Incident ID based on reason and stage for uniqueness
    nonce = f"{reason}:{stage}:{time.time()}"
    incident_id = hashlib.sha256(nonce.encode("utf-8")).hexdigest()[:16]
    
    incident_data = {
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "stage": stage,
        "reason": reason,
        "registry_hash": registry_hash,
        "environment_hash": environment_hash,
        "artifact_hashes": artifact_hashes or {},
        "python_version": platform.python_version(),
        "incident_id": incident_id
    }
    
    filename = f"governance_incident__{incident_id}.json"
    
    # Incident files are written to the project root for immediate visibility
    try:
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(incident_data, f, indent=2)
    except Exception as e:
        print(f"CRITICAL: Failed to write incident log: {e}")

    print("\n" + "!" * 80)
    print("GOVERNANCE HALT PROTOCOL ACTIVATED")
    print(f"REASON: {reason}")
    print(f"STAGE: {stage}")
    print(f"INCIDENT LOG: {filename}")
    print("!" * 80 + "\n")
    
    sys.exit(1)
