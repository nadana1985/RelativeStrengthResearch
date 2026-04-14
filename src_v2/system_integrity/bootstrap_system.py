import os
import sys
import shutil
import json
import subprocess
from pathlib import Path
from datetime import datetime, timezone

# Project Root Setup
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

def run_command(cmd, env=None):
    print(f"Executing: {' '.join(cmd)}")
    result = subprocess.run(cmd, env=env, capture_output=False)
    if result.returncode != 0:
        print(f"CRITICAL FAILURE: Command failed with code {result.returncode}")
        sys.exit(1)

def main():
    print("=== FULL SYSTEM RE-BOOTSTRAP STARTING ===")
    
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    archive_base = PROJECT_ROOT / "data" / "archive"
    archive_base.mkdir(parents=True, exist_ok=True)
    
    # 0. Phase 0: Hard Reset (Mandatory)
    print("--- Phase 0: Hard Reset ---")
    
    # Archive Production
    prod_dir = PROJECT_ROOT / "data" / "raw_production"
    if prod_dir.exists() and any(prod_dir.iterdir()):
        target = archive_base / f"raw_production_{timestamp}"
        shutil.move(str(prod_dir), str(target))
        print(f"  Archived raw_production to {target}")
    prod_dir.mkdir(parents=True, exist_ok=True)
    
    # Archive Derived
    derived_dir = PROJECT_ROOT / "data" / "derived"
    if derived_dir.exists() and any(derived_dir.iterdir()):
        target = archive_base / f"derived_{timestamp}"
        shutil.move(str(derived_dir), str(target))
        print(f"  Archived derived to {target}")
    
    # Re-initialize derived subdirs
    for layer in ["layer2", "layer2_6", "layer2_7", "layer5_ctle", "layer5"]:
        (derived_dir / layer).mkdir(parents=True, exist_ok=True)
        
    # Archive Snapshots
    snap_dir = PROJECT_ROOT / "governance" / "snapshots"
    if snap_dir.exists() and any(snap_dir.iterdir()):
        target = archive_base / f"snapshots_{timestamp}"
        shutil.copytree(str(snap_dir), str(target)) # Copy instead of move for snapshots to avoid breaking links if any
        # Delete contents
        for f in snap_dir.iterdir():
            if f.is_file(): f.unlink()
        print(f"  Archived snapshots to {target}")

    # Clear Staging
    staging_dir = PROJECT_ROOT / "data" / "raw_staging"
    if staging_dir.exists():
        shutil.rmtree(staging_dir)
    staging_dir.mkdir(parents=True, exist_ok=True)
    
    fixed_dir = PROJECT_ROOT / "data" / "raw_staging_fixed"
    if fixed_dir.exists():
        shutil.rmtree(fixed_dir)
    fixed_dir.mkdir(parents=True, exist_ok=True)

    # 1. Phase 1: Fresh Ingestion from Binance
    print("--- Phase 1: Fresh Ingestion ---")
    env = os.environ.copy()
    env["PYTHONPATH"] = str(PROJECT_ROOT)
    run_command([sys.executable, str(PROJECT_ROOT / "src_v2" / "layer1" / "ingest_raw_binance.py")], env=env)

    # 1.5 Initialize Bootstrap Registry
    print("--- Phase 1.5: Initialize Registry ---")
    run_command([sys.executable, str(PROJECT_ROOT / "src_v2" / "system_integrity" / "init_registry.py")], env=env)

    # 2. Phase 2-4: Governed Rebuild (Full Pipeline)
    print("--- Phases 2-4: Governed Rebuild & Determinism Check ---")
    # Setting required tokens for production mode
    env["_GOVERNANCE_ORCHESTRATOR_TOKEN"] = "BOOTSTRAP_AUTHORITY"
    env["EXECUTION_MODE"] = "production"
    
    # Run the governed pipeline (which handles L1-L5 and the Replay Validator)
    run_command([sys.executable, str(PROJECT_ROOT / "src_v2" / "run_pipeline_governed.py")], env=env)

    print("=== FULL SYSTEM RE-BOOTSTRAP COMPLETE ===")

if __name__ == "__main__":
    main()
