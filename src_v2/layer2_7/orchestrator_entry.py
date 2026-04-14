import os
import sys
import json
import numpy as np
import pandas as pd
from pathlib import Path

# Add project root to sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src_v2.layer2_7.core.metrics.quality import compute_quality
from src_v2.layer2_7.artifact.serializer import build_l2_7_artifact_payload, compute_l2_7_content_hash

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
    
    l2_6_dir = os.path.join(PROJECT_ROOT, "data", "derived", "layer2_6")
    l2_6_daily_dir = os.path.join(PROJECT_ROOT, "data", "derived", "layer2_6_daily")
    target_dir = os.path.join(PROJECT_ROOT, "data", "derived", "layer2_7")
    os.makedirs(target_dir, exist_ok=True)
    
    # 1. Discover artifacts
    l2_6_files = [f for f in os.listdir(l2_6_dir) if f.startswith("structural_state__") and f.endswith(".json")]
    l2_6_daily_files = [f for f in os.listdir(l2_6_daily_dir) if f.startswith("structural_state__daily__") and f.endswith(".json")]
    
    weekly_map = {}
    for f in l2_6_files:
        with open(os.path.join(l2_6_dir, f), 'r', encoding='utf-8') as fh:
            data = json.load(fh)
            weekly_map[data['symbol']] = (f, data)
            
    daily_map = {}
    for f in l2_6_daily_files:
        with open(os.path.join(l2_6_daily_dir, f), 'r', encoding='utf-8') as fh:
            data = json.load(fh)
            daily_map[data['symbol']] = (f, data)

    # 1.5 Filter valid symbols (Resilience Layer)
    valid_symbols = []
    
    ts_set_counts = {}
    for symbol, (f, data) in daily_map.items():
        ts_tuple = tuple(data['timestamps'])
        ts_set_counts[ts_tuple] = ts_set_counts.get(ts_tuple, 0) + 1
    
    if not ts_set_counts:
        print("Error: No daily artifacts found at all.")
        return

    authoritative_ts_set = max(ts_set_counts, key=ts_set_counts.get)
    
    for symbol in list(daily_map.keys()):
        f, data = daily_map[symbol]
        ts_list = data['timestamps']
        
        is_healthy = True
        if len(ts_list) > 1:
            diffs = np.diff(ts_list)
            if len(set(diffs)) != 1:
                print(f"Warning: Daily frequency not constant for {symbol}. Skipping...")
                is_healthy = False
        
        if tuple(ts_list) != authoritative_ts_set:
            print(f"Warning: Timestamp set for {symbol} deviates from authoritative baseline. Skipping...")
            is_healthy = False
            
        if is_healthy:
            valid_symbols.append(symbol)
        else:
            daily_map.pop(symbol, None)
            weekly_map.pop(symbol, None)

    print(f"Resilience Check: {len(valid_symbols)} symbols cleared for L2.7 processing.")

    # 2. Process each symbol
    for symbol in weekly_map:
        try:
            if symbol not in daily_map:
                continue
                
            f_l2_6, l2_6_payload = weekly_map[symbol]
            f_l2_6_daily, l2_6_daily_payload = daily_map[symbol]
            
            print(f"Processing Layer 2.7 for {symbol} (Dual Resolution)...")
            
            weekly_ts = l2_6_payload['timestamps']
            daily_ts = l2_6_daily_payload['timestamps']
            daily_states = l2_6_daily_payload['structural_states']
            weekly_states = l2_6_payload['structural_states']
            
            alignment_scores = []
            early_signals = []
            daily_signal_strengths = []
            daily_states_extracted = []
            
            for i, w_start in enumerate(weekly_ts):
                w_end = w_start + 604800000
                bucket_indices = [k for k, t in enumerate(daily_ts) if w_start <= t < w_end]
                
                if len(bucket_indices) == 0:
                     bucket_indices = [len(daily_ts) - 1]
                
                last_daily_idx = bucket_indices[-1]
                last_daily_state = daily_states[last_daily_idx]
                weekly_state = weekly_states[i]
                
                valid_states = {"HIGHER_HIGH", "HIGHER_LOW", "LOWER_HIGH", "LOWER_LOW", "HH", "HL", "LH", "LL"}
                if last_daily_state not in valid_states:
                    raise ValueError(f"Invalid daily state {last_daily_state}")
                
                alignment_score = 1 if last_daily_state == weekly_state else 0
                alignment_scores.append(alignment_score)
                
                early_signal = 0
                if len(bucket_indices) > 1:
                    bucket_states = [daily_states[k] for k in bucket_indices]
                    if len(set(bucket_states)) > 1:
                        early_signal = 1
                early_signals.append(early_signal)
                
                daily_signal_strength = 0
                if early_signal == 1:
                    bullish = ("HIGHER_HIGH", "HIGHER_LOW", "HH", "HL")
                    bearish = ("LOWER_HIGH", "LOWER_LOW", "LH", "LL")
                    if last_daily_state in bullish:
                        daily_signal_strength = 1
                    elif last_daily_state in bearish:
                        daily_signal_strength = -1
                daily_signal_strengths.append(daily_signal_strength)
                daily_states_extracted.append(last_daily_state)

            df_weekly = pd.DataFrame({
                'open': l2_6_payload['open'],
                'high': l2_6_payload['high'],
                'low': l2_6_payload['low'],
                'close': l2_6_payload['close']
            })
            
            q_scores = compute_quality(
                df_weekly[['open', 'high', 'low', 'close']],
                l2_6_payload["structural_states"],
                l2_6_payload["events"]
            )
            
            def nan_to_none(lst):
                return [None if (isinstance(x, float) and np.isnan(x)) else x for x in lst]

            payload = build_l2_7_artifact_payload(
                symbol=symbol,
                timestamps=l2_6_payload["timestamps"],
                quality_scores=nan_to_none(q_scores.tolist()),
                daily_structural_states=daily_states_extracted,
                weekly_structural_states=l2_6_payload["structural_states"],
                alignment_scores=alignment_scores,
                early_signals=early_signals,
                daily_signal_strengths=daily_signal_strengths,
                sidecar={
                    "l2_6_weekly_sha": f_l2_6.replace("structural_state__", "").replace(".json", ""),
                    "l2_6_daily_sha": f_l2_6_daily.replace("structural_state__daily__", "").replace(".json", ""),
                    "contract_version": "L2.7_RS_DUAL_RES_v1",
                    "temporal_resolution": "multi",
                    "resolutions": ["daily", "weekly"],
                    "alignment_rule": "last_daily_in_week",
                    "constitution_version": registry.get("constitution_version_registry", "v2.0"),
                    "governance_state": "Active",
                    "code_identity_hash": code_identity_hash,
                    "execution_registry_hash": execution_registry_hash,
                    "domain": "RS_STATE_LEVEL"
                }
            )
            
            canonical_json, sha256_hex = compute_l2_7_content_hash(payload)
            
            out_path = os.path.join(target_dir, f"metric_output__{sha256_hex}.json")
            with open(out_path, 'w', encoding='utf-8') as out:
                out.write(canonical_json)
            print(f"  Saved: {out_path}")

        except Exception as e:
            print(f"  Error processing {symbol}: {str(e)}. Skipping symbol...")
            continue
            
    print("[INFO] stage LAYER2_7 completed")

if __name__ == "__main__":
    main()
