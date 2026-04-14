import os
import sys
import json
import datetime
import numpy as np
import pandas as pd
from pathlib import Path

# Add project root to sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src_v2.layer2_6.core import run_layer2_6_pipeline
from src_v2.layer2_6.artifact.serializer import build_l2_6_artifact_payload, compute_l2_6_content_hash

def validate_execution_authority():
    root = PROJECT_ROOT
    registry_path = os.path.join(root, 'governance', 'governance_registry.json')
    
    if not os.path.exists(registry_path):
        raise FileNotFoundError(f"Governance registry missing at {registry_path}")
        
    with open(registry_path, 'r', encoding='utf-8') as f:
        registry = json.load(f)

    token = os.environ.get("_GOVERNANCE_ORCHESTRATOR_TOKEN")
    if not token and os.environ.get("EXECUTION_MODE") == "production":
        raise PermissionError("Direct execution prohibited in production.")
    return registry

def main():
    registry = validate_execution_authority()
    ex_reg = registry.get("execution_registry", {})
    code_identity_hash = ex_reg.get("code_identity_hash")
    execution_registry_hash = ex_reg.get("execution_registry_hash")
    
    l2_dir = os.path.join(PROJECT_ROOT, "data", "derived", "layer2")
    target_dir = os.path.join(PROJECT_ROOT, "data", "derived", "layer2_6_daily")
    os.makedirs(target_dir, exist_ok=True)
    
    # 1. Discover L2 RS artifacts
    l2_files = [f for f in os.listdir(l2_dir) if f.startswith("rs_output__") and f.endswith(".json") and not f.endswith(".meta.json")]
    
    if not l2_files:
        print("No artifacts found.")
        return

    for f in l2_files:
        l2_path = os.path.join(l2_dir, f)
        with open(l2_path, 'r', encoding='utf-8') as fh:
            l2_artifact = json.load(fh)
            
        symbol = l2_artifact.get("symbol")
        rs_levels = l2_artifact.get("rs")
        timestamps = l2_artifact.get("timestamps")
        sidecar_l2 = l2_artifact.get("sidecar", {})
        symbol = l2_artifact.get("symbol")
        rs_levels = l2_artifact.get("rs")
        timestamps = l2_artifact.get("timestamps")
        sidecar_l2 = l2_artifact.get("sidecar", {})
            
        print(f"Processing Layer 2.6 for {symbol} (DAILY RS Domain)...")
        
        # 2. Daily RS (Asset-Native Timeline)
        o = np.array(rs_levels, dtype=np.float64)
        h = o.copy()
        l = o.copy()
        c = o.copy()
        
        o.flags.writeable = False
        h.flags.writeable = False
        l.flags.writeable = False
        c.flags.writeable = False
        
        try:
            # 3. Execute Pipeline
            # The core logic handles NaN by treating them as non-events/preserving state
            states, events, highs, lows = run_layer2_6_pipeline(o, h, l, c)
            
            # 4. Build Payload and Hash
            def nan_to_none(lst):
                return [None if (isinstance(x, float) and np.isnan(x)) else x for x in lst]

            from src_v2.layer2_6.core.transition_matrix import MATRIX_HASH

            payload = build_l2_6_artifact_payload(
                symbol=symbol,
                timestamps=timestamps,  # Use native L2 timestamps
                structural_states=states.tolist(),
                events=nan_to_none(events.tolist()),
                open_rs=nan_to_none(o.tolist()),
                high_rs=nan_to_none(h.tolist()),
                low_rs=nan_to_none(l.tolist()),
                close_rs=nan_to_none(c.tolist()),
                sidecar={
                    "upstream_l2_sha": f.replace("rs_output__", "").replace(".json", ""),
                    "contract_version": "L2.6_RS_DAILY_v1",
                    "event_definition_version": "L2.6_EVENTS_v1",
                    "transition_matrix_version": MATRIX_HASH,
                    "constitution_version": registry.get("constitution_version_registry", "v2.0"),
                    "governance_state": sidecar_l2.get("governance_state"),
                    "code_identity_hash": code_identity_hash,
                    "execution_registry_hash": execution_registry_hash,
                    "domain": "RS_STATE_LEVEL",
                    "temporal_resolution": "daily",
                    "timezone": "UTC"
                }
            )
            
            canonical_json, sha256_hex = compute_l2_6_content_hash(payload)
            
            # 5. Write Artifact
            # Artifact naming format: structural_state__daily__<hash>.json
            out_path = os.path.join(target_dir, f"structural_state__daily__{sha256_hex}.json")
            with open(out_path, 'w', encoding='utf-8') as out:
                out.write(canonical_json)
                
            print(f"  Saved: {out_path}")
        except Exception as e:
            if "Insufficient bars" in str(e):
                print(f"  SKIPPING {symbol}: {e}")
                continue
            raise e

if __name__ == "__main__":
    main()
