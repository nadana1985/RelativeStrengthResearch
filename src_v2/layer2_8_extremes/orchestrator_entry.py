import os
import json
import hashlib
import logging
from datetime import datetime, timezone
from pathlib import Path

# Try to import GovernanceViolation, fallback to Exception if not found (though it should be there)
try:
    from src_v2.layer0_g.exceptions import GovernanceViolation
except ImportError:
    class GovernanceViolation(Exception):
        pass

# Config
LAYER_STAGE = "LAYER2_8"
# Use absolute paths or relative to project root
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
INPUT_DIR = PROJECT_ROOT / "data" / "raw_production"
OUTPUT_DIR = PROJECT_ROOT / "data" / "derived" / "layer2_8_extremes"

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(LAYER_STAGE)

def canonical_json_serialize(obj: dict) -> str:
    """Deterministic JSON serialization for hashing."""
    return json.dumps(obj, sort_keys=True, separators=(',', ':'), ensure_ascii=False)

def compute_hash(payload: dict) -> str:
    """SHA256 of canonical JSON."""
    return hashlib.sha256(canonical_json_serialize(payload).encode('utf-8')).hexdigest()

def validate_l1_artifact(filename: str, data: list):
    """
    FAIL CONDITIONS (MANDATORY):
    - filename does not match {symbol}__{hash}.json
    - JSON parse failure (handled by caller)
    - missing fields: ts, high, low, close
    - ts not strictly increasing
    - len(ts) != len(high/low/close)
    - any NaN / Inf values
    - high < low (violates L1 invariant)
    - empty dataset
    """
    if "__" not in filename or not filename.endswith(".json"):
        raise GovernanceViolation(f"Invalid filename format: {filename}")
    
    parts = filename.replace(".json", "").split("__")
    if len(parts) != 2:
        raise GovernanceViolation(f"Filename must be {{symbol}}__{{hash}}.json: {filename}")
        
    symbol = parts[0]
    if not symbol or not symbol.strip() or " " in symbol:
        raise GovernanceViolation(f"Invalid symbol in filename: {symbol}")
        
    if not data:
        raise GovernanceViolation(f"Empty dataset for {symbol}")
        
    last_ts = -1
    for i, entry in enumerate(data):
        if not all(k in entry for k in ["ts", "high", "low", "close"]):
            raise GovernanceViolation(f"Missing mandatory fields in {symbol} at index {i}")
            
        ts = entry["ts"]
        high = float(entry["high"])
        low = float(entry["low"])
        close = float(entry["close"])
        
        if ts <= last_ts:
            raise GovernanceViolation(f"Non-increasing timestamp in {symbol} at {ts}")
        last_ts = ts
        
        # NaN/Inf check (NaN check: x != x)
        if any(x != x or x == float('inf') or x == float('-inf') for x in [high, low, close]):
            raise GovernanceViolation(f"NaN or Inf detected in {symbol} at {ts}")
            
        if high < low:
            raise GovernanceViolation(f"L1 Invariant Violation: high < low in {symbol} at {ts}")
            
    return symbol

def process_symbol(filename: str):
    file_path = INPUT_DIR / filename
    with open(file_path, 'r', encoding='utf-8') as f:
        try:
            data = json.load(f)
        except json.JSONDecodeError:
            raise GovernanceViolation(f"JSON parse failure: {filename}")
            
    symbol = validate_l1_artifact(filename, data)
    
    # 1. Base Prices
    highs = [float(e["high"]) for e in data]
    lows = [float(e["low"]) for e in data]
    closes = [float(e["close"]) for e in data]
    timestamps = [e["ts"] for e in data]
    
    ath = max(highs)
    # Get all indices where high == ath, typically we take the first one or latest. 
    # Let's take the first one for consistency.
    ath_idx = highs.index(ath)
    ath_ts = timestamps[ath_idx]
    
    atl = min(lows)
    atl_idx = lows.index(atl)
    atl_ts = timestamps[atl_idx]
    
    curr_price = closes[-1]
    now_ts = timestamps[-1] # Dataset-bound time reference
    
    # Yearly Grouping
    yearly = {}
    for i, ts in enumerate(timestamps):
        # Explicit UTC Year Derivation
        dt = datetime.fromtimestamp(ts / 1000, tz=timezone.utc)
        year_str = str(dt.year)
        h = highs[i]
        l = lows[i]
        
        if year_str not in yearly:
            yearly[year_str] = {"high": h, "high_ts": ts, "low": l, "low_ts": ts}
        else:
            if h > yearly[year_str]["high"]:
                yearly[year_str]["high"] = h
                yearly[year_str]["high_ts"] = ts
            if l < yearly[year_str]["low"]:
                yearly[year_str]["low"] = l
                yearly[year_str]["low_ts"] = ts

    # 2. Derived Metrics
    # Division Safety
    if ath == atl:
        pos_in_range = 1.0
        dist_to_ath = 0.0
        dd_from_ath = 0.0
        recovery_from_atl = 0.0
    else:
        pos_in_range = (curr_price - atl) / (ath - atl)
        dist_to_ath = (curr_price - ath) / ath
        dd_from_ath = dist_to_ath # User defined as same
        
        if atl == 0:
            recovery_from_atl = 0.0
        else:
            recovery_from_atl = (curr_price - atl) / atl

    ms_per_day = 86400000
    days_since_ath = int((now_ts - ath_ts) / ms_per_day)
    days_since_atl = int((now_ts - atl_ts) / ms_per_day)
    days_ath_to_atl = int((atl_ts - ath_ts) / ms_per_day)
    days_atl_to_now = int((now_ts - atl_ts) / ms_per_day)

    payload = {
        "symbol": symbol,
        "ath": ath,
        "ath_timestamp": ath_ts,
        "atl": atl,
        "atl_timestamp": atl_ts,
        "current_price": curr_price,
        "distance_to_ath_pct": dist_to_ath,
        "drawdown_from_ath_pct": dd_from_ath,
        "recovery_from_atl_pct": recovery_from_atl,
        "days_since_ath": days_since_ath,
        "days_since_atl": days_since_atl,
        "position_in_range": pos_in_range,
        "days_ath_to_atl": days_ath_to_atl,
        "days_atl_to_now": days_atl_to_now,
        "yearly": yearly,
        "sidecar": {}
    }
    
    h = compute_hash(payload)
    out_name = f"extremes__{symbol}__{h}.json"
    
    with open(OUTPUT_DIR / out_name, 'w', encoding='utf-8') as f:
        f.write(canonical_json_serialize(payload))
        
    return out_name

def run_pipeline():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    
    # 1. Deterministic Discovery
    if not INPUT_DIR.exists():
        raise FileNotFoundError(f"Input directory missing: {INPUT_DIR}")
        
    # Exclude meta files and hidden files
    files = sorted([f for f in os.listdir(INPUT_DIR) if f.endswith(".json") and not f.endswith(".meta.json")])
    expected_symbols = len(files)
    produced_symbols = 0
    
    logger.info(f"Starting L2.8 Execution: {expected_symbols} symbols found.")
    
    for filename in files:
        try:
            out_name = process_symbol(filename)
            produced_symbols += 1
            if produced_symbols % 50 == 0:
                logger.info(f"Processed {produced_symbols}/{expected_symbols}...")
        except Exception as e:
            logger.error(f"Execution Failed for {filename}: {str(e)}")
            raise
            
    # Universe Consistency Check
    if expected_symbols != produced_symbols:
        raise GovernanceViolation(f"Universe Inconsistency: {expected_symbols} expected, {produced_symbols} produced.")
    
    logger.info(f"L2.8 Execution Complete. {produced_symbols} artifacts emitted.")

if __name__ == "__main__":
    run_pipeline()
