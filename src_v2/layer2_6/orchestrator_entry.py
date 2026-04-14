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
    target_dir = os.path.join(PROJECT_ROOT, "data", "derived", "layer2_6")
    os.makedirs(target_dir, exist_ok=True)
    
    # 1. Discover L2 RS artifacts
    l2_files = [f for f in os.listdir(l2_dir) if f.startswith("rs_output__") and f.endswith(".json") and not f.endswith(".meta.json")]
    
    for f in l2_files:
        l2_path = os.path.join(l2_dir, f)
        with open(l2_path, 'r', encoding='utf-8') as fh:
            l2_artifact = json.load(fh)
            
        symbol = l2_artifact.get("symbol")
        rs_levels = l2_artifact.get("rs")
        timestamps = l2_artifact.get("timestamps")
        sidecar_l2 = l2_artifact.get("sidecar", {})
            
        print(f"Processing Layer 2.6 for {symbol} (RS Domain)...")
        
        # 2. Resample RS series to Weekly RS-OHLC
        df = pd.DataFrame({
            'rs': rs_levels,
            'ts': timestamps
        })
        df['open_time'] = pd.to_datetime(df['ts'], unit='ms', utc=True)
        df = df.set_index('open_time')
        
        # Define RS-OHLC aggregation: first, max, min, last
        # We do NOT dropna() to preserve alignment and NaN gaps
        df_weekly = df['rs'].resample('W-MON', label='left', closed='left').agg({
            'open': 'first',
            'high': 'max',
            'low': 'min',
            'close': 'last'
        })
        
        # 3. Execute Pipeline
        o = df_weekly['open'].values.astype(np.float64).copy()
        h = df_weekly['high'].values.astype(np.float64).copy()
        l = df_weekly['low'].values.astype(np.float64).copy()
        c = df_weekly['close'].values.astype(np.float64).copy()
        
        o.flags.writeable = False
        h.flags.writeable = False
        l.flags.writeable = False
        c.flags.writeable = False
        
        # INVARIANT: All L2.6 processing must be Weekly
        timestamps_ms = (df_weekly.index.view(np.int64) // 10**6).tolist()
        for ts_ms in timestamps_ms:
            ts_dt = datetime.datetime.utcfromtimestamp(ts_ms / 1000.0)
            if ts_dt.weekday() != 0: # 0 = Monday
                raise ValueError(f"Temporal Drift Detected: Timestamp {ts_dt} is not a Monday")

        try:
            # The core logic must handle NaN gaps internally (skip windows)
            states, events, highs, lows = run_layer2_6_pipeline(o, h, l, c)
            
            # 4. Build Payload and Hash
            def nan_to_none(lst):
                return [None if (isinstance(x, float) and np.isnan(x)) else x for x in lst]

            from src_v2.layer2_6.core.transition_matrix import MATRIX_HASH

            payload = build_l2_6_artifact_payload(
                symbol=symbol,
                timestamps=timestamps_ms,
                structural_states=states.tolist(),
                events=nan_to_none(events.tolist()),
                open_rs=nan_to_none(o.tolist()),
                high_rs=nan_to_none(h.tolist()),
                low_rs=nan_to_none(l.tolist()),
                close_rs=nan_to_none(c.tolist()),
                sidecar={
                    "upstream_l2_sha": f.replace("rs_output__", "").replace(".json", ""),
                    "contract_version": "L2.6_RS_WEEKLY_v1",
                    "event_definition_version": "L2.6_EVENTS_v1",
                    "transition_matrix_version": MATRIX_HASH,
                    "constitution_version": registry.get("constitution_version_registry", "v2.0"),
                    "governance_state": sidecar_l2.get("governance_state"),
                    "code_identity_hash": code_identity_hash,
                    "execution_registry_hash": execution_registry_hash,
                    "domain": "RS_STATE_LEVEL",
                    "temporal_resolution": "weekly",
                    "resample_rule": "W-MON",
                    "timezone": "UTC"
                }
            )
            
            canonical_json, sha256_hex = compute_l2_6_content_hash(payload)
            
            # 5. Write Artifact
            out_path = os.path.join(target_dir, f"structural_state__{sha256_hex}.json")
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
