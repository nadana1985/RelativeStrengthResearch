"""
GOVERNED FULL PIPELINE RUNNER — L1 Ingestion through L5 + SIAP
Re-ingests all symbols from Binance (full history), derives all layers,
re-seals governance registry, and generates SIAP snapshot.

Freeze target: 2026-04-05 (1743811200000 ms)
"""
import os
import sys
import json
import subprocess
import datetime
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
os.chdir(PROJECT_ROOT)

# Ensure PYTHONPATH
env = os.environ.copy()
env["PYTHONPATH"] = str(PROJECT_ROOT)
env["OMP_NUM_THREADS"] = "1"
env["MKL_NUM_THREADS"] = "1"
env["OPENBLAS_NUM_THREADS"] = "1"
env["NUMEXPR_NUM_THREADS"] = "1"

PYTHON = sys.executable

def run_step(label, args, check=True):
    print(f"\n{'='*60}")
    print(f"  STEP: {label}")
    print(f"{'='*60}")
    result = subprocess.run(args, env=env, check=False)
    if result.returncode != 0 and check:
        print(f"\n[FATAL] Step '{label}' failed with code {result.returncode}. Halting.")
        sys.exit(result.returncode)
    return result.returncode

def setup_environment():
    import shutil
    print("Cleaning up staging and production raw data...")
    staging = PROJECT_ROOT / "data" / "raw_staging"
    production = PROJECT_ROOT / "data" / "raw_production"
    
    # 1. Clean Staging
    if staging.exists():
        shutil.rmtree(staging, ignore_errors=True)
    staging.mkdir(parents=True, exist_ok=True)
    
    # 2. Archive Production (optional, but safer to just move for now)
    archive_dir = PROJECT_ROOT / "data" / "archive" / f"run_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}"
    archive_dir.mkdir(parents=True, exist_ok=True)
    
    if production.exists():
        # Move items instead of rmtree for safety
        for item in production.iterdir():
            try:
                shutil.move(str(item), str(archive_dir / item.name))
            except Exception as e:
                print(f"Error moving {item.name}: {e}")
    production.mkdir(parents=True, exist_ok=True)
    print(f"Cleanup complete. Archives moved to {archive_dir.name}")

def main():
    print(f"\n{'='*60}")
    print("  GOVERNED FULL PIPELINE RUNNER")
    print(f"  Started: {datetime.datetime.utcnow().isoformat()}Z")
    print(f"  Freeze:  2026-04-05 (1743811200000 ms)")
    print(f"{'='*60}\n")
    
    setup_environment()

    # ── STEP 1 ──────────────────────────────────────────────────
    # Re-ingest from Binance (full history, start_ts=0)
    # This writes raw data to data/raw_staging/
    run_step(
        "L1 — Binance Full History Ingestion",
        [PYTHON, "src_v2/layer1/ingest_binance.py"]
    )

    # ── STEP 2 ──────────────────────────────────────────────────
    # L1 Governance Pipeline: transform, validate, freeze-apply,
    # compute hashes, write to data/raw_production/
    run_step(
        "L1 — Governance Correction Pipeline (freeze + hash)",
        [PYTHON, "-m", "src_v2.layer1.l1_governance_pipeline"]
    )

    # ── STEP 3 ──────────────────────────────────────────────────
    # L2: Compute RS ratio for each symbol vs BTC
    run_step(
        "L2 — RS Series Derivation",
        [PYTHON, "-m", "src_v2.layer2.orchestrator_entry"]
    )

    # ── STEP 4 ──────────────────────────────────────────────────
    # L2.6 Weekly: RS structural state classification
    run_step(
        "L2.6 — RS Structural State (Weekly)",
        [PYTHON, "-m", "src_v2.layer2_6.orchestrator_entry"]
    )

    # ── STEP 5 ──────────────────────────────────────────────────
    # L2.6 Daily: Daily resolution structural state
    run_step(
        "L2.6 Daily — RS Structural State (Daily)",
        [PYTHON, "-m", "src_v2.layer2_6_daily.orchestrator_entry"]
    )

    # ── STEP 6 ──────────────────────────────────────────────────
    # L2.7: Quality metrics from RS OHLC
    run_step(
        "L2.7 — Quality Metrics",
        [PYTHON, "-m", "src_v2.layer2_7.orchestrator_entry"]
    )

    # ── STEP 7 ──────────────────────────────────────────────────
    # L4B: CTLE (Cycle Time & Level Estimation)
    run_step(
        "L4B — CTLE (Cycle Time & Level Estimation)",
        [PYTHON, "-m", "src_v2.layer4b.orchestrator_entry"]
    )

    # ── STEP 8 ──────────────────────────────────────────────────
    # L5: Final ranking composite
    run_step(
        "L5 — Final Ranking Composite",
        [PYTHON, "-m", "src_v2.layer5.run_layer5_production"]
    )

    # ── STEP 9 ──────────────────────────────────────────────────
    # Generate SIAP Snapshot + seal registry
    run_step(
        "SIAP — System Integrity Snapshot Generation",
        [PYTHON, "-m", "src_v2.system_integrity.generate_siap_snapshot"]
    )

    print(f"\n{'='*60}")
    print("  ALL STEPS COMPLETE")
    print(f"  Finished: {datetime.datetime.utcnow().isoformat()}Z")
    print(f"{'='*60}")
    print("\nNext step: restart the UX read model server to pick up new artifacts.")

if __name__ == "__main__":
    main()
