import os
import sys
import json
import requests
import datetime
import time
from pathlib import Path

# Add project root to sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src_v2.layer1.orchestrator_entry import run_l1_pipeline, validate_execution_authority
from src_v2.layer1.schema_guard import convert_binance_array_to_dict

def load_universe():
    path = PROJECT_ROOT / "data" / "governance" / "universe_snapshot.json"
    with open(path, "r", encoding="utf-8") as f:
        snapshot = json.load(f)
    return sorted(snapshot["symbols"])

# Freeze config and incremental logic removed for full-history recovery.

def fetch_klines_paginated(symbol, start_ts=0):
    """
    Fetch ALL klines from Binance with pagination and monotonic guards.
    """
    print(f"  Fetching FULL HISTORY for {symbol}...")
    url = "https://api1.binance.com/api/v3/klines"
    all_records = []
    current_start = start_ts
    batch_num = 1
    
    max_retries = 5
    
    while True:
        params = {
            "symbol": symbol,
            "interval": "1d",
            "startTime": current_start,
            "limit": 1000
        }
            
        success = False
        raw_records = []
        for attempt in range(max_retries):
            try:
                resp = requests.get(url, params=params, timeout=10)
                if resp.status_code == 429:
                    print(f"    Rate limit hit (429), sleeping 60s (Attempt {attempt+1}/{max_retries})...")
                    time.sleep(60)
                    continue
                resp.raise_for_status()
                raw_records = resp.json()
                success = True
                break
            except (requests.exceptions.RequestException, requests.exceptions.HTTPError) as e:
                wait = (attempt + 1) * 2
                print(f"    Network error: {e}. Retrying in {wait}s ({attempt+1}/{max_retries})...")
                time.sleep(wait)
        
        if not success:
            print(f"  CRITICAL FAILURE for {symbol} after {max_retries} retries.")
            return all_records
            
        if not raw_records:
            # TRUE TERMINATION CONDITION
            break
            
        normalized = [convert_binance_array_to_dict(r) for r in raw_records]
        all_records.extend(normalized)
        
        last_ts = raw_records[-1][0] # open_time
        close_ts = raw_records[-1][6] # close_time
        
        print(f"    Batch {batch_num}: rows={len(raw_records)}, total={len(all_records)}, last_close={close_ts}")
        
        # Next start must be STRICTLY after current batch open_time to progress
        # Better: next start is last close_time + 1
        new_start = close_ts + 1
        
        if new_start <= current_start:
             raise RuntimeError(f"Timestamp did not advance: {new_start} <= {current_start}")
             
        current_start = new_start
        batch_num += 1
        
        # Remove artificial break at < 1000
        time.sleep(0.1)
        
    return all_records

def main():
    validate_execution_authority()
    
    symbols = load_universe()
    target_dir = PROJECT_ROOT / "data" / "raw_staging"
    target_dir.mkdir(parents=True, exist_ok=True)
    
    print(f"Starting governed ingestion for {len(symbols)} symbols to {target_dir}...")
    
    for symbol in symbols:
        print(f"Processing {symbol}...")
        
        # FULL HISTORY: Ignore existing records for FETCH.
        # We will re-fetch everything to ensure no truncation.
        final_records = fetch_klines_paginated(symbol, start_ts=0)
        
        if not final_records:
            print(f"  Skipping {symbol}: No records found from Binance.")
            continue
            
        # 4. Save RAW to staging (NO governance until l1_governance_pipeline)
        output_path = target_dir / f"{symbol}_raw.json"
        
        try:
            with open(output_path, "w", encoding="utf-8") as f:
                json.dump(final_records, f)
            print(f"  Staged {len(final_records)} total records to {output_path.name}.")
        except Exception as e:
            print(f"  FAILED {symbol}: {e}")

if __name__ == "__main__":
    main()
