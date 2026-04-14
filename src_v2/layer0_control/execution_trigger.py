import json
import argparse
import sys
import os
import subprocess
from pathlib import Path

# Add project root to sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# Import L0-Control modules
from src_v2.layer0_control.freeze_manager import get_authoritative_freeze
from src_v2.layer0_control.universe_manager import get_symbol_universe
from src_v2.layer0_control.artifact_resolver import resolve_l1_inputs
from src_v2.layer0_control.env_validator import validate_environment
from src_v2.layer0_control.ingestion_controller import get_ingestion_config

MANIFEST_DIR = PROJECT_ROOT / "data" / "context"
MANIFEST_PATH = MANIFEST_DIR / "execution_manifest.json"

def generate_manifest(dry_run=False):
    """
    Orchestrates pre-validation and generates the ExecutionManifest.
    """
    print("--- L0-Control: Execution Pre-check ---")
    
    # 1. Environment Validation
    validate_environment()
    print("  ✓ Environment validated.")
    
    # 2. Freeze Boundary Resolution
    freeze_info = get_authoritative_freeze()
    print(f"  ✓ Freeze boundary resolved: {freeze_info['freeze_date_utc']} (Derived from {freeze_info['freeze_timestamp_ms']})")
    
    # 3. Universe Resolution
    symbols = get_symbol_universe()
    print(f"  ✓ Universe resolved: {len(symbols)} symbols.")
    
    # 4. Ingestion Control
    ingest_config = get_ingestion_config()
    print(f"  ✓ Ingestion parameters set (start_ts: {ingest_config['start_ts']}).")
    
    # 5. Artifact Resolution (Source: Staging for L1)
    l1_inputs, missing = resolve_l1_inputs()
    print(f"  ✓ Artifact resolver: {len(l1_inputs)} inputs found.")
    if missing:
        print(f"  ⚠ Missing symbols in staging: {len(missing)} (First 5: {missing[:5]})")
    
    # Build Manifest
    # Note: Using Path(p).resolve() for canonicalization
    raw_inputs = sorted([str(Path(p).resolve()) for p in l1_inputs])
    
    manifest = {
        "version": "1.0",
        "generated_at": freeze_info.get("freeze_date_utc"), # Using derived freeze date as ref
        "env_fingerprint": "VERIFIED",
        "freeze": freeze_info,
        "universe": {
            "count": len(symbols),
            "symbols": symbols
        },
        "ingestion": ingest_config,
        "staging": {
            "l1_inputs": raw_inputs, # DETERMINISTIC ORDER
            "missing_inputs": missing
        },
        "raw_inputs": raw_inputs # Explicitly required by L1
    }
    
    if not dry_run:
        MANIFEST_DIR.mkdir(parents=True, exist_ok=True)
        with open(MANIFEST_PATH, "w", encoding="utf-8") as f:
            json.dump(manifest, f, indent=2, sort_keys=True)
        print(f"\n--- ExecutionManifest saved to {MANIFEST_PATH} ---")
    else:
        print("\n--- DRY-RUN COMPLETE (Manifest NOT saved) ---")
        # Canonical Print
        print(json.dumps(manifest, indent=2, sort_keys=True))
        
    return manifest

def main():
    parser = argparse.ArgumentParser(description="L0-Control Execution Trigger")
    parser.add_argument("--dry-run", action="store_true", help="Validate without generating manifest or triggering pipeline.")
    args = parser.parse_args()
    
    try:
        manifest = generate_manifest(dry_run=args.dry_run)
        
        if not args.dry_run:
            print("\n--- Triggering Governed Pipeline (L0-G) ---")
            # Step 1: Trigger run_pipeline_governed.py with the manifest
            # L0-Control -> L0-G (Orchestrator)
            governed_pipeline = "src_v2/run_pipeline_governed.py"
            subprocess.run([
                sys.executable,
                governed_pipeline,
                "--execution-manifest", str(MANIFEST_PATH)
            ], check=True)
            
    except Exception as e:
        print(f"\nFATAL: L0-Control validation failed.")
        print(f"FAILED_REASON: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
