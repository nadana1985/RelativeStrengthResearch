import os
import sys
import json
import hashlib
from pathlib import Path
from datetime import datetime, timezone

# Add project root to sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

def load_universe():
    path = PROJECT_ROOT / "data" / "governance" / "universe_snapshot.json"
    with open(path, "r", encoding="utf-8") as f:
        snapshot = json.load(f)
    return snapshot

def load_freeze_config():
    path = PROJECT_ROOT / "data" / "governance" / "DATA_WINDOW_v2.0.json"
    if not path.exists():
         return None
    with open(path, "r", encoding="utf-8") as f:
        config = json.load(f)
    return config.get("freeze_timestamp_ms")

def compute_canonical_sha256(records):
    canonical = json.dumps(records, sort_keys=True, separators=(',', ':'))
    return hashlib.sha256(canonical.encode('utf-8')).hexdigest()

def is_numeric(s):
    try:
        float(s)
        return True
    except (ValueError, TypeError):
        return False

def format_ts(ts_ms):
    return datetime.fromtimestamp(ts_ms / 1000, tz=timezone.utc).strftime('%Y-%m-%d')

def verify_l1_audit():
    print("=== LAYER-1 DEEP ARTIFACT INTEGRITY INSPECTION ===\n")
    
    # 1. UNIVERSE COMPLETENESS
    universe_snapshot = load_universe()
    symbols = universe_snapshot["symbols"]
    expected_count = 234
    
    if len(symbols) != expected_count:
        print(f"[!] FAIL: Universe size mismatch. Expected {expected_count}, got {len(symbols)}")
    else:
        print(f"[*] PASS: Universe size confirmed ({expected_count})")
        
    target_dir = PROJECT_ROOT / "data" / "raw_production"
    freeze_ts = load_freeze_config()
    print(f"[*] Freeze Boundary: {format_ts(freeze_ts) if freeze_ts else 'NONE'}")
    
    # Cross-run determinism storage
    baseline_hashes = {}
    baseline_path = PROJECT_ROOT / "l1_baseline_hashes.json"
    if baseline_path.exists():
        with open(baseline_path, "r") as f:
            baseline_hashes = json.load(f)
            
    current_hashes = {}
    
    failures = []
    total_inspected = 0
    
    # 12. SYMBOL ORDER DETERMINISM
    if symbols != sorted(symbols):
        failures.append("Universe symbols not sorted alphabetically")
        print("[!] FAIL: Universe symbols not sorted alphabetically")
    else:
        print("[*] PASS: Universe order deterministic (alphabetical)")
    
    for idx, symbol in enumerate(symbols):
        if idx % 50 == 0:
            print(f"  Processing {idx}/{len(symbols)}...")
        total_inspected += 1
        artifact_path = target_dir / f"{symbol}.json"
        meta_path = target_dir / f"{symbol}.meta.json"
        
        # Check existence
        if not artifact_path.exists():
            failures.append(f"{symbol}: Missing data artifact (.json)")
            continue
        if not meta_path.exists():
            failures.append(f"{symbol}: Missing sidecar (.meta.json)")
            continue
            
        try:
            with open(artifact_path, "r") as f:
                records = json.load(f)
            with open(meta_path, "r") as f:
                meta = json.load(f)
                
            # 2. FILE NAMING & INTERNAL SYMBOL INTEGRITY
            if meta.get("symbol") != symbol:
                failures.append(f"{symbol}: Meta symbols mismatch. Found: {meta.get('symbol')}")
                
            # 3. SCHEMA VALIDATION
            # Required fields: ts, open, high, low, close, volume (mapping ts to open_time)
            required_price_fields = ["open", "high", "low", "close", "volume"]
            for i, r in enumerate(records):
                if "open_time" not in r:
                    failures.append(f"{symbol}: Missing 'open_time' (ts) at index {i}")
                    break
                
                ts = r["open_time"]
                if not isinstance(ts, int):
                    failures.append(f"{symbol}: 'open_time' is not integer at index {i}")
                
                for pf in required_price_fields:
                    if pf not in r:
                        failures.append(f"{symbol}: Missing field '{pf}' at index {i}")
                        break
                    if not is_numeric(r[pf]):
                        failures.append(f"{symbol}: Field '{pf}' is not numeric at index {i}")
                else: continue
                break
                
            # 4. & 5. & 6. & 7. TIMESTAMP & GAP CHECKS
            last_ts = -1
            timestamps = []
            expected_delta = 86400000 # 1 day
            
            for i, r in enumerate(records):
                ts = r["open_time"]
                timestamps.append(ts)
                
                if last_ts != -1:
                    # 4. Ordering
                    if ts <= last_ts:
                         failures.append(f"{symbol}: Timestamp order failure at index {i}: {last_ts} -> {ts}")
                    
                    # 5. & 6. Interval Consistency & Gap Detection
                    if ts - last_ts != expected_delta:
                        gap_date = format_ts(last_ts + expected_delta)
                        failures.append(f"{symbol}: Gap detected! Missing candle for {gap_date}")
                last_ts = ts
                
            # 7. DUPLICATE TIMESTAMP DETECTION
            if len(timestamps) != len(set(timestamps)):
                 failures.append(f"{symbol}: Explicit duplicate timestamps detected")
                 
            # 7. FREEZE BOUNDARY ENFORCEMENT
            if freeze_ts:
                latest_ts = records[-1]["open_time"]
                if latest_ts > freeze_ts:
                    failures.append(f"{symbol}: Freeze boundary violation! Latest TS {format_ts(latest_ts)} > {format_ts(freeze_ts)}")
                    
            # 8. SIDE CAR VALIDATION
            required_meta = ["artifact_sha256", "symbol", "schema_version", "constitution_version", "source_endpoint", "ingestion_timestamp"]
            for mf in required_meta:
                 if mf not in meta:
                      failures.append(f"{symbol}: Sidecar missing required field: {mf}")
                      
            # 9. ARTIFACT HASH CONSISTENCY
            computed_hash = compute_canonical_sha256(records)
            stored_hash = meta.get("artifact_sha256")
            if computed_hash != stored_hash:
                 failures.append(f"{symbol}: Artifact hash mismatch! Sidecar: {stored_hash[:8]}..., Actual: {computed_hash[:8]}...")
                 
            current_hashes[symbol] = computed_hash
            
            # 11. CANONICAL JSON SERIALIZATION
            with open(artifact_path, "r") as f:
                 raw_content = f.read().replace("\r\n", "\n")
                 # Project uses indent=2, sort_keys=True
                 expected_content = json.dumps(records, indent=2, sort_keys=True).replace("\r\n", "\n")
                 if raw_content != expected_content:
                      failures.append(f"{symbol}: Non-canonical serialization (whitespace or key order)")

        except json.JSONDecodeError:
            failures.append(f"{symbol}: JSON decode failure")
        except Exception as e:
            failures.append(f"{symbol}: Unexpected error: {e}")

    # 10. DATA RANGE VALIDATION
    anchor_symbols = {"BTCUSDT": 1502928000000, "ETHUSDT": 1502928000000}
    for s, expected_start in anchor_symbols.items():
        if s in symbols:
            p = target_dir / f"{s}.json"
            if p.exists():
                try:
                    with open(p, "r") as f:
                        data = json.load(f)
                        if data[0]["open_time"] != expected_start:
                            failures.append(f"{s}: First timestamp mismatch. Expected {expected_start}, got {data[0]['open_time']}")
                except: pass

    # 14. CROSS-RUN DETERMINISM
    determinism_pass = True
    if baseline_hashes:
        print("[*] Checking cross-run determinism...")
        determinism_failures = 0
        for s, h in current_hashes.items():
            if s in baseline_hashes:
                if baseline_hashes[s] != h:
                    print(f"  [!] FAIL: Determinism mismatch for {s}")
                    determinism_failures += 1
            else:
                print(f"  [i] INFO: New symbol {s} not in baseline.")
        if determinism_failures == 0:
             print("  [*] PASS: Cross-run determinism confirmed.")
        else:
             failures.append(f"Determinism: {determinism_failures} symbols failed baseline comparison")
             determinism_pass = False
    else:
        print(f"[*] Storing current hashes as baseline for future runs: {baseline_path.name}")
        with open(baseline_path, "w") as f:
            json.dump(current_hashes, f, indent=2)

    # FINAL SUMMARY
    print("\n" + "="*40)
    print("      LAYER-1 AUDIT SUMMARY")
    print("="*40)
    print(f"Total Symbols:      {len(symbols)}")
    print(f"Inspected:          {total_inspected}")
    print(f"Failures:           {len(failures)}")
    print("-" * 40)
    
    unique_failures = list(dict.fromkeys(failures))
    if unique_failures:
        print("TOP FAILURES:")
        for f in unique_failures[:15]:
            print(f"  [FAIL] {f}")
        if len(unique_failures) > 15:
            print(f"  ... and {len(unique_failures) - 15} more types of failures.")
        print("\nRESULT: FAIL")
        print("Layer-2 activation is PROHIBITED.")
    else:
        print("\nRESULT: PASS")
        print("Layer-1 artifacts are VERIFIED and IMMUTABLE.")
        print("Layer-2 activation is ALLOWED.")
    print("="*40)

if __name__ == "__main__":
    verify_l1_audit()
