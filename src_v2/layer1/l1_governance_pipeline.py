import os
import sys
import json
import glob
import hashlib
import shutil
import uuid
from datetime import datetime, timezone
from pathlib import Path

# Project Root Setup
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# Import utilities from the repository
from src_v2.layer0_g.registry_validator import compute_registry_hash
from src_v2.system_integrity.code_hasher import compute_v2_code_hash
from tools.update_execution_registry import capture_environment_fingerprint, canonical_serialize

# Configuration
STAGING_DIR = PROJECT_ROOT / "data" / "raw_staging"
FIXED_DIR = PROJECT_ROOT / "data" / "raw_staging_fixed"
PROD_DIR = PROJECT_ROOT / "data" / "raw_production"
ARCHIVE_BASE = PROJECT_ROOT / "data" / "archive"
GOVERNANCE_DIR = PROJECT_ROOT / "governance"
REGISTRY_PATH = GOVERNANCE_DIR / "governance_registry.json"
FREEZE_CONFIG = PROJECT_ROOT / "data" / "governance" / "DATA_WINDOW_v2.0.json"

SCHEMA_VERSION = "L1_SCHEMA_v1.2"
CONSTITUTION_VERSION = "SYSTEM_INVARIANTS_v1.5.1"

def get_freeze_timestamp():
    with open(FREEZE_CONFIG, "r", encoding="utf-8") as f:
        return json.load(f)["freeze_timestamp_ms"]

def get_file_content_hash(filepath: Path) -> str:
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()

def transform_and_validate(raw_records: list, symbol: str, freeze_ts: int) -> tuple[list, list]:
    transformed = []
    corrections = []
    seen_ts = set()
    
    # Binance Raw format: [[open_time, open, high, low, close, volume, ...], ...]
    # Dict format: [{"open_time": ..., "open": ..., ...}, ...]
    
    for i, r in enumerate(raw_records):
        try:
            if isinstance(r, list):
                # Raw list format
                ts = int(r[0])
                r_o_raw = r[1]
                r_h_raw = r[2]
                r_l_raw = r[3]
                r_c_raw = r[4]
                r_v_raw = r[5]
            else:
                # Dict format (fallback/legacy)
                ts = int(r.get("open_time", r.get("ts")))
                r_o_raw = r.get("open")
                r_h_raw = r.get("high")
                r_l_raw = r.get("low")
                r_c_raw = r.get("close")
                r_v_raw = r.get("volume")

            if ts > freeze_ts:
                continue
                
            if ts in seen_ts:
                 continue # Just skip duplicates for raw ingest resilience
            seen_ts.add(ts)
            
            # Map, Type Enforcement, and Explicit Rounding (8 decimals)
            r_o = round(float(r_o_raw), 8)
            r_h = round(float(r_h_raw), 8)
            r_l = round(float(r_l_raw), 8)
            r_c = round(float(r_c_raw), 8)
            r_v = round(float(r_v_raw), 8)
            
            # Transformation: Ensure OHLC Invariants (Clamping)
            fixed_h = max(r_h, r_o, r_c)
            fixed_l = min(r_l, r_o, r_c)
            
            if fixed_h != r_h:
                corrections.append({
                    "ts": ts,
                    "field": "high",
                    "original_value": r_h,
                    "corrected_value": fixed_h
                })
                print(f"  [CORRECTION] Symbol {symbol} at ts {ts}: Clamped H({r_h}->{fixed_h})")
            
            if fixed_l != r_l:
                corrections.append({
                    "ts": ts,
                    "field": "low",
                    "original_value": r_l,
                    "corrected_value": fixed_l
                })
                print(f"  [CORRECTION] Symbol {symbol} at ts {ts}: Clamped L({r_l}->{fixed_l})")

            record = {
                "ts": ts,
                "open": r_o,
                "high": fixed_h,
                "low": fixed_l,
                "close": r_c,
                "volume": r_v
            }
            
            # Validation: Null/NaN/Inf
            for k, v in record.items():
                if v is None or (isinstance(v, float) and (v != v or v == float('inf') or v == float('-inf'))):
                    raise ValueError(f"Null/NaN/Inf detected in field {k} at ts {ts}")
            
            transformed.append(record)
        except (KeyError, ValueError, TypeError) as e:
            print(f"  [TYPE_VIOLATION/SCHEMA_VIOLATION] Symbol {symbol} failed at record {i}: {e}")
            raise e
            
    # Final check: ordering
    for i in range(1, len(transformed)):
        if transformed[i]["ts"] <= transformed[i-1]["ts"]:
            raise ValueError(f"Ordering violation at index {i} for {symbol}")
            
    return transformed, corrections

def serialize_canonical(data):
    return json.dumps(data, sort_keys=True, separators=(",", ":"), ensure_ascii=False)

def compute_sha256(serialized_str: str) -> str:
    return hashlib.sha256(serialized_str.encode('utf-8')).hexdigest()

def update_registry(final_l1_hash: str):
    print("Updating Governance Registry...")
    with open(REGISTRY_PATH, "r", encoding="utf-8") as f:
        registry = json.load(f)
        
    # 1. Update L1 hash and Stage info
    registry["artifact_hash_map"]["RAW_L1"] = final_l1_hash
    
    # Update stage registry for L1
    l1_script_path = "src_v2/layer1/l1_governance_pipeline.py"
    abs_l1_script = PROJECT_ROOT / l1_script_path
    script_hash = get_file_content_hash(abs_l1_script)
    
    registry["stage_registry"]["LAYER1"]["script"] = l1_script_path
    registry["stage_registry"]["LAYER1"]["sha256"] = script_hash
    registry["stage_registry"]["LAYER1"]["last_updated_utc"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    registry["stage_registry"]["LAYER1"]["contract_version"] = "v1.2" 
    
    # Increment minor version in constitution_version_registry
    cv = registry.get("constitution_version_registry", "v1.5")
    if "v1.5" in cv:
        registry["constitution_version_registry"] = "v1.5.1"
    
    # 2. Recompute Intermediate Hashes
    registry["execution_registry"]["code_identity_hash"] = compute_v2_code_hash("src_v2")
    registry["execution_registry"]["environment_fingerprint"] = capture_environment_fingerprint()
    
    # Compute execution_registry_hash
    exec_reg = dict(registry["execution_registry"])
    exec_reg.pop("execution_registry_hash", None)
    registry["execution_registry"]["execution_registry_hash"] = compute_sha256(serialize_canonical(exec_reg))
    
    # Update environment_hash if needed (using current fingerprint)
    # registry["environment_hash"] = ... (Omitted as env hasn't changed, but code identity covers it)
    
    # 3. Seal Registry
    registry["registry_hash"] = ""
    registry["registry_hash"] = compute_registry_hash(registry)
    
    # 4. Save
    with open(REGISTRY_PATH, "w", encoding="utf-8", newline="\n") as f:
        f.write(canonical_serialize(registry))
    print(f"Registry updated and sealed. New Registry Hash: {registry['registry_hash']}")

def process_all_symbols(raw_files, freeze_ts, code_hash, env_fingerprint, execution_id, output_dir):
    symbol_hashes = {}
    for fp_str in raw_files:
        fp = Path(fp_str)
        # Upgrade 1 & 2: Hard fail on bad staging input
        if "__" in fp.stem:
            print(f"[L1 BLOCKED] Invalid staging file detected: {fp.name}")
            raise Exception("Staging contract violation: '__' in filename stem")
        if not fp.name.endswith("_raw.json"):
            print(f"[L1 BLOCKED] Non-raw file in staging: {fp.name}")
            raise Exception("Staging contract violation: missing '_raw.json' suffix")

        # Step 0: Symbol extraction using split("__")
        symbol = fp.stem.split("__")[0].replace("_raw", "")

        # Upgrade 3: Symbol purity assert
        if "__" in symbol:
            print(f"[L1 SYMBOL ERROR] {symbol} (contains '__' after extraction)")
            raise Exception(f"L1 SYMBOL ERROR: {symbol}")
        if not symbol.isalnum():
            print(f"[L1 INVALID SYMBOL] {symbol} (contains non-alphanumeric characters)")
            raise Exception(f"L1 INVALID SYMBOL: {symbol}")
        if symbol.endswith(".meta"): continue
        
        with open(fp, "r", encoding="utf-8") as f:
            raw_data = json.load(f)
        
        fixed_data, corrections = transform_and_validate(raw_data, symbol, freeze_ts)
        serialized = serialize_canonical(fixed_data)
        sha = compute_sha256(serialized)
        
        artifact_path = output_dir / f"{symbol}__{sha}.json"
        meta_path = output_dir / f"{symbol}__{sha}.meta.json"
        
        with open(artifact_path, "w", encoding="utf-8") as f:
            f.write(serialized)
        
        sidecar = {
            "artifact_sha256": sha,
            "symbol": symbol,
            "schema_version": SCHEMA_VERSION,
            "freeze_timestamp_ms": freeze_ts,
            "code_identity_hash": code_hash,
            "environment_fingerprint": env_fingerprint,
            "upstream_source": "binance_raw_ingestion",
            "upstream_artifact_hash": get_file_content_hash(fp),
            "constitution_version": CONSTITUTION_VERSION,
            "execution_id": execution_id,
            "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "governance_state": "Active",
            "data_corrections_applied": len(corrections) > 0,
            "correction_type": "OHLC_CLAMP" if len(corrections) > 0 else None,
            "correction_count": len(corrections),
            "correction_details": corrections
        }
        
        with open(meta_path, "w", encoding="utf-8") as f:
            f.write(serialize_canonical(sidecar))
            
        symbol_hashes[symbol] = sha
    return symbol_hashes

def robust_rmtree(path: Path):
    import time
    for _ in range(5):
        try:
            if path.exists():
                shutil.rmtree(path)
            return
        except PermissionError:
            time.sleep(0.5)
    if path.exists():
        shutil.rmtree(path, ignore_errors=True)

def run_pipeline():
    print("--- L1 Governance Correction Pipeline Starting ---")
    
    # Elite Upgrade 3: Enforce empty production before run
    if PROD_DIR.exists() and any(PROD_DIR.iterdir()):
        print(f"[WARNING] raw_production not empty before run: {PROD_DIR}")
        # Not a hard halt yet, but logged as per instruction.
    
    import argparse
    parser = argparse.ArgumentParser(description="L1 Governance Pipeline")
    parser.add_argument("--execution-manifest", type=str, help="Path to ExecutionManifest")
    args, _ = parser.parse_known_args()
    
    freeze_ts = get_freeze_timestamp()
    execution_id = str(uuid.uuid4())
    env_fingerprint = capture_environment_fingerprint()
    code_hash = compute_v2_code_hash("src_v2")
    
    # --- File Resolution Logic ---
    manifest_path = args.execution_manifest
    files = None
    manifest_data = None
    
    if manifest_path:
        with open(manifest_path, "r", encoding="utf-8") as f:
            manifest_data = json.load(f)
            
        # Micro-Guard #3: Manifest Structure Validation
        assert isinstance(manifest_data.get("raw_inputs"), list), "Manifest 'raw_inputs' must be a list"
        assert all(isinstance(p, str) for p in manifest_data["raw_inputs"]), "All 'raw_inputs' must be strings"
        
        files = manifest_data["raw_inputs"]
        print(f"[L1] Resolved {len(files)} files from manifest: {manifest_path}")
    else:
        # Fallback to Glob
        files = glob.glob(str(STAGING_DIR / "*.json"))
        print(f"[L1] Resolved {len(files)} files from glob: {STAGING_DIR}")

    # Micro-Guard #1: Absolute Path Canonicalization
    files = [str(Path(p).resolve()) for p in files]
    
    # Micro-Guard #2: Duplicate Check
    assert len(files) == len(set(files)), "Duplicate paths detected after normalization"
    
    # Deterministic Sorting (Must happen AFTER normalization)
    raw_files = sorted(files)
    
    # Elite Upgrade 2: Fail-fast BEFORE loop
    bad_files = []
    for f in raw_files:
        p = Path(f)
        if "__" in p.stem or not p.name.endswith("_raw.json"):
            bad_files.append(p.name)
    
    if bad_files:
        for bf in bad_files:
            print(f"[L1 BLOCKED] Staging contract violation: {bf}")
        raise Exception(f"[L1 HALT] Staging contains {len(bad_files)} invalid files")

    # Logging Parity Check
    print(f"[L1] Using {len(raw_files)} files from {'manifest' if manifest_path else 'glob'}")
    print(f"[L1] First 5 files: {raw_files[:5]}")
    
    if not raw_files:
        print("FATAL: No files found for processing.")
        sys.exit(1)
    
    # Temp folder for atomic swap
    temp_dir = PROJECT_ROOT / "data" / f"raw_staging_fixed_tmp_{execution_id[:8]}"
    robust_rmtree(temp_dir)
    temp_dir.mkdir(parents=True, exist_ok=True)
    
    print(f"Processing {len(raw_files)} symbols in Run 1...")
    try:
        hashes_run1 = process_all_symbols(raw_files, freeze_ts, code_hash, env_fingerprint, execution_id, temp_dir)
        
        print("Verifying determinism in Run 2 (memory-only)...")
        # Run 2: memory only comparison
        hashes_run2 = {}
        for fp_str in raw_files:
            fp = Path(fp_str)
            # Use same robust extraction and invariants in Run 2
            symbol = fp.stem.split("__")[0].replace("_raw", "")
            if not symbol.isalnum() or "__" in symbol:
                raise Exception(f"Run 2 Symbol Invariant Failure: {symbol}")
                
            if symbol.endswith(".meta"): continue
            with open(fp, "r", encoding="utf-8") as f:
                raw_data = json.load(f)
            fixed_data, _ = transform_and_validate(raw_data, symbol, freeze_ts)
            hashes_run2[symbol] = compute_sha256(serialize_canonical(fixed_data))
            
        if hashes_run1 != hashes_run2:
            raise RuntimeError("Determinism Failure: Run 1 and Run 2 produced different hashes.")
        print("Determinism check PASSED.")
        
    except Exception as e:
        print(f"  [FAILURE] Pipeline aborted: {e}")
        robust_rmtree(temp_dir)
        sys.exit(1)
            
    # Atomic Promotion to STAGING_FIXED
    print("Finalizing promotion to staging_fixed...")
    if FIXED_DIR.exists():
        shutil.rmtree(FIXED_DIR)
    os.rename(temp_dir, FIXED_DIR)
    
    # Final Promotion to PRODUCTION
    print("Promoting artifacts to production...")
    for fp in FIXED_DIR.glob("*.json"):
        # Copy to production, replacing old artifacts
        shutil.copy2(fp, PROD_DIR / fp.name)
        
    # Update Governance Registry
    collective_l1_hash = compute_sha256(serialize_canonical(hashes_run1))
    update_registry(collective_l1_hash)
    
    # SIAP Snapshot Generation
    print("Triggering SIAP Snapshot...")
    from src_v2.system_integrity.generate_siap_snapshot import generate_siap
    snap_path, system_hash = generate_siap()
    print(f"SIAP Snapshot: {system_hash}")
    
    # Downstream Archival
    archive_tag = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    archive_dir = ARCHIVE_BASE / archive_tag
    archive_dir.mkdir(parents=True, exist_ok=True)
    print(f"Archiving downstream artifacts to {archive_dir}...")
    
    # List of layers to archive
    layers = ["layer2", "layer2_6", "layer2_7", "layer5", "layer5_ctle"]
    for layer in layers:
        d_dir = PROJECT_ROOT / "data" / "derived" / layer
        if d_dir.exists() and any(d_dir.iterdir()):
             target = archive_dir / layer
             shutil.move(str(d_dir), str(target))
             d_dir.mkdir(parents=True, exist_ok=True) # Recreate empty for recompute
             print(f"  Archived {layer}")
             
    print(f"--- L1 Governance Correction Pipeline Complete (EXECUTION_ID: {execution_id}) ---")

if __name__ == "__main__":
    run_pipeline()
