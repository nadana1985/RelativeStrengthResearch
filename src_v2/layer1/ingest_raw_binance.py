import os
import sys
import json
import requests
import time
from pathlib import Path
from datetime import datetime, timezone

# Project Root Setup
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# Configuration
UNIVERSE_CONFIG = PROJECT_ROOT / "data" / "governance" / "universe_snapshot.json"
STAGING_DIR = PROJECT_ROOT / "data" / "raw_staging"

def load_universe():
    with open(UNIVERSE_CONFIG, "r", encoding="utf-8") as f:
        return json.load(f)["symbols"]

def fetch_raw_klines(symbol, limit=1000):
    """Fetch raw OHLCV data from Binance API."""
    url = "https://api.binance.com/api/v3/klines"
    params = {
        "symbol": symbol,
        "interval": "1d",
        "limit": limit
    }
    
    max_retries = 5
    for attempt in range(max_retries):
        try:
            resp = requests.get(url, params=params, timeout=15)
            if resp.status_code == 429:
                print(f"  [WARN] Rate limit hit for {symbol}, sleeping 60s...")
                time.sleep(60)
                continue
            resp.raise_for_status()
            return resp.json()
        except Exception as e:
            wait = (attempt + 1) * 2
            print(f"  [ERROR] {symbol} fetch failed: {e}. Retrying in {wait}s...")
            time.sleep(wait)
    
    print(f"  [FATAL] Failed to fetch {symbol} after {max_retries} attempts.")
    return None

def main():
    print("--- Phase 1: Raw Ingestion from Binance ---")
    STAGING_DIR.mkdir(parents=True, exist_ok=True)
    
    symbols = load_universe()
    print(f"Target Universe: {len(symbols)} symbols")
    
    count = 0
    for symbol in symbols:
        print(f"Fetching {symbol}...")
        raw_data = fetch_raw_klines(symbol)
        
        if raw_data:
            target_path = STAGING_DIR / f"{symbol}_raw.json"
            with open(target_path, "w", encoding="utf-8") as f:
                json.dump(raw_data, f)
            print(f"  Saved: {target_path}")
            count += 1
        
        # Polite delay
        time.sleep(0.1)
        
    print(f"--- Ingestion Complete: {count}/{len(symbols)} symbols processed ---")

if __name__ == "__main__":
    main()
