"""
LAYER-4B ORCHESTRATOR ENTRYPOINT
Deterministic execution gate for Lead/Lag Detection (CTLE v2).

Mission: Detect temporal offset between Daily and Weekly structural transitions in RS domain.

DAG position: L2.6 → L4B → L5
"""
import os
import sys
import json
import glob
import hashlib
import datetime
import pandas as pd
import numpy as np
from pathlib import Path

# Ensure project root is importable
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src_v2.layer4b.environment_lock import ACTIVE_ENVIRONMENT_FINGERPRINT
from src_v2.layer4b.hash_surface import build_cross_section_input_hash
from src_v2.layer4b.freeze_guard import enforce_freeze_prefix
from src_v2.layer4b.artifact import issue_l4b_artifact


# ---------------------------------------------------------------------------
# GOVERNANCE AUTHORITY
# ---------------------------------------------------------------------------

def validate_execution_authority():
    """
    Enforces that this script was called via an authorized orchestrator.
    Development mode: passes if no token is set.
    Production mode: requires _GOVERNANCE_ORCHESTRATOR_TOKEN.
    """
    if "pytest" in sys.modules:
        return True

    execution_mode = os.environ.get("EXECUTION_MODE", "development")
    token = os.environ.get("_GOVERNANCE_ORCHESTRATOR_TOKEN")

    if not token and execution_mode == "production":
        raise RuntimeError("FATAL: Direct script execution prohibited in production.")

    if not token:
        # Development: bypass allowed
        return True

    registry_path = os.path.join(PROJECT_ROOT, "governance", "governance_registry.json")
    if not os.path.exists(registry_path):
        raise FileNotFoundError("Governance registry missing.")

    with open(registry_path, "r", encoding="utf-8") as f:
        registry = json.load(f)

    l4b_stage = registry.get("stage_registry", {}).get("LAYER4B")
    if not l4b_stage:
        raise PermissionError("L4B not structurally mapped in governance stage_registry.")

    if l4b_stage.get("contract_version") != "v2.1":
        raise ValueError("L4B stage_registry must enforce contract_version v2.1")

    return True


# ---------------------------------------------------------------------------
# DETERMINISTIC ARTIFACT DISCOVERY
# ---------------------------------------------------------------------------

def _load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def _discover_l1_artifacts(raw_dir):
    """
    Returns sorted list of (symbol, data_path, meta_path, artifact_sha).
    Deterministic: sorted by symbol name.
    """
    meta_files = sorted(glob.glob(os.path.join(raw_dir, "*.meta.json")))
    entries = []
    for mpath in meta_files:
        meta = _load_json(mpath)
        symbol = meta.get("symbol")
        data_path = mpath.replace(".meta.json", ".json")
        if not os.path.exists(data_path):
            raise RuntimeError(f"Missing upstream data for symbol {symbol}: {data_path} not found")
        entries.append({
            "symbol": symbol,
            "data_path": data_path,
            "meta_path": mpath,
            "artifact_sha": meta.get("artifact_sha256", "UNKNOWN"),
        })
    entries.sort(key=lambda x: x["symbol"])
    return entries


def _discover_l2_artifacts(l2_dir, symbol):
    """
    Returns the latest L2 artifact for the given symbol.
    L2 artifacts store the symbol in .meta.json.
    Deterministic: sorted descending by filename (content-addressable SHA).
    """
    meta_files = sorted(
        glob.glob(os.path.join(l2_dir, "rs_output__*.meta.json")), reverse=True
    )
    for mpath in meta_files:
        meta = _load_json(mpath)
        if meta.get("symbol") == symbol:
            data_path = mpath.replace(".meta.json", ".json")
            if os.path.exists(data_path):
                return data_path, meta
    return None, None


def _discover_l2_6_artifact_for_symbol(l2_6_dir, symbol):
    """
    Returns the L2.6 structural state artifact (WEEKLY) that matches the given symbol.
    """
    files = sorted(glob.glob(os.path.join(l2_6_dir, "structural_state__*.json")))
    for fpath in files:
        payload = _load_json(fpath)
        if payload.get("symbol") == symbol:
            return fpath, payload
    return None, None


def _discover_l2_6_daily_artifact_for_symbol(l2_6_daily_dir, symbol):
    """
    Returns the L2.6 structural state artifact (DAILY) that matches the given symbol.
    """
    files = sorted(glob.glob(os.path.join(l2_6_daily_dir, "structural_state__daily__*.json")))
    for fpath in files:
        payload = _load_json(fpath)
        if payload.get("symbol") == symbol:
            return fpath, payload
    return None, None


def _discover_l2_7_artifact_for_symbol(l2_7_dir, symbol):
    """
    Returns the L2.7 quality metric artifact that matches the given symbol.
    """
    files = sorted(glob.glob(os.path.join(l2_7_dir, "metric_output__*.json")))
    for fpath in files:
        payload = _load_json(fpath)
        if payload.get("symbol") == symbol:
            return fpath, payload
    return None, None


# ---------------------------------------------------------------------------
# PANEL BUILDER
# ---------------------------------------------------------------------------

def build_ctle_panels(l1_entries, l2_6_dir, l2_6_daily_dir, freeze_timestamp_ms):
    """
    Builds Daily and Weekly structural state panels for CTLE v2.
    
    Returns: (df_daily, df_weekly)
    """
    print(f"  [DEBUG] Pre-indexing L2.6 artifacts from {l2_6_dir} and {l2_6_daily_dir}...")
    
    # O(N) Optimization: Build lookup maps once
    weekly_files = glob.glob(os.path.join(l2_6_dir, "structural_state__*.json"))
    weekly_map = {}
    for fpath in weekly_files:
        payload = _load_json(fpath)
        weekly_map[payload.get("symbol")] = (fpath, payload)

    daily_files = glob.glob(os.path.join(l2_6_daily_dir, "structural_state__daily__*.json"))
    daily_map = {}
    for fpath in daily_files:
        payload = _load_json(fpath)
        daily_map[payload.get("symbol")] = (fpath, payload)

    daily_records = []
    weekly_records = []

    for entry in l1_entries:
        symbol = entry["symbol"]
        if symbol == "BTCUSDT":
            print(f"  Skipping {symbol} (Base Asset)...")
            continue

        # --- L2.6 Weekly ---
        w_path, w_payload = weekly_map.get(symbol, (None, None))
        # --- L2.6 Daily ---
        d_path, d_payload = daily_map.get(symbol, (None, None))

        if w_path is None or d_path is None:
            print(f"  Warning: Missing upstream data for symbol {symbol}, skipping...")
            continue

        # Build DataFrames
        df_w = pd.DataFrame({
            "ts_ms": w_payload.get("timestamps", []),
            "state": w_payload.get("structural_states", []),
            "symbol": symbol
        })
        df_d = pd.DataFrame({
            "ts_ms": d_payload.get("timestamps", []),
            "state": d_payload.get("structural_states", []),
            "symbol": symbol
        })

        # Filter to freeze window
        df_w = df_w[df_w["ts_ms"] <= freeze_timestamp_ms]
        df_d = df_d[df_d["ts_ms"] <= freeze_timestamp_ms]

        if not df_w.empty:
            weekly_records.append(df_w)
        if not df_d.empty:
            daily_records.append(df_d)

    if not daily_records or not weekly_records:
        raise RuntimeError("FATAL: Structural data panels are empty.")

    df_daily = pd.concat(daily_records, ignore_index=True)
    df_weekly = pd.concat(weekly_records, ignore_index=True)
    
    return df_daily, df_weekly


# ---------------------------------------------------------------------------
# AGGREGATE UPSTREAM HASHES
# ---------------------------------------------------------------------------

def _aggregate_sha(paths):
    """Computes a deterministic SHA256 over a sorted list of file paths."""
    hasher = hashlib.sha256()
    for p in sorted(paths):
        hasher.update(os.path.basename(p).encode("utf-8"))
        with open(p, "rb") as f:
            hasher.update(f.read())
    return hasher.hexdigest()


# ---------------------------------------------------------------------------
# MAIN PIPELINE ENTRYPOINT
# ---------------------------------------------------------------------------

def main():
    print("--- LAYER-4B CTLE ORCHESTRATOR STARTED ---")

    # 1. Governance gate
    validate_execution_authority()

    # 2. Load governance configuration
    registry_path = os.path.join(PROJECT_ROOT, "governance", "governance_registry.json")
    with open(registry_path, "r", encoding="utf-8") as f:
        registry = json.load(f)

    freeze_authority = registry.get("freeze_authority_registry", {})
    freeze_timestamp_ms = freeze_authority.get("freeze_timestamp_ms")
    if freeze_timestamp_ms is None:
        raise RuntimeError("FATAL: freeze_timestamp_ms not found in governance_registry.")

    freeze_timestamp_iso = datetime.datetime.utcfromtimestamp(
        freeze_timestamp_ms / 1000.0
    ).strftime("%Y-%m-%dT%H:%M:%SZ")

    constitution_version = registry.get("constitution_version_registry", "v1.5")
    universe_snapshot_version = "v1.0"
    sensitivity_registry_version = "v2.0"

    # 3. Discover upstream directories
    raw_dir        = os.path.join(PROJECT_ROOT, "data", "raw_production")
    l2_6_dir       = os.path.join(PROJECT_ROOT, "data", "derived", "layer2_6")
    l2_6_daily_dir = os.path.join(PROJECT_ROOT, "data", "derived", "layer2_6_daily")
    l2_7_dir       = os.path.join(PROJECT_ROOT, "data", "derived", "layer2_7")
    target_dir     = os.path.join(PROJECT_ROOT, "data", "derived", "layer5_ctle")
    os.makedirs(target_dir, exist_ok=True)

    # 4. Deterministic artifact discovery
    print("  Discovering upstream artifacts...")
    l1_entries = _discover_l1_artifacts(raw_dir)
    if not l1_entries:
        print("FATAL: No L1 artifacts found.")
        sys.exit(1)

    # 5. Build CTLE panels
    print("  Building CTLE structural panels (Daily + Weekly)...")
    df_daily, df_weekly = build_ctle_panels(l1_entries, l2_6_dir, l2_6_daily_dir, freeze_timestamp_ms)
    print(f"  Daily panel: {df_daily.shape} | Weekly panel: {df_weekly.shape}")

    # 6. Execute CTLE engine (Event-Driven)
    print("  Executing CTLE v2 engine...")
    from src_v2.layer4b.engine import run_ctle_panel
    df_ctle = run_ctle_panel(df_daily, df_weekly)

    # 7. Aggregate upstream SHAs for audit lineage
    l1_shas  = [e["artifact_sha"] for e in l1_entries]
    l1_aggregate_sha = hashlib.sha256("|".join(sorted(l1_shas)).encode()).hexdigest()

    l2_6_files = sorted(glob.glob(os.path.join(l2_6_dir, "structural_state__*.json")))
    l2_6_daily_files = sorted(glob.glob(os.path.join(l2_6_daily_dir, "structural_state__daily__*.json")))
    l2_7_files = sorted(glob.glob(os.path.join(l2_7_dir, "metric_output__*.json")))
    
    l2_6_aggregate_sha       = _aggregate_sha(l2_6_files)       if l2_6_files       else "NONE"
    l2_6_daily_aggregate_sha = _aggregate_sha(l2_6_daily_files) if l2_6_daily_files else "NONE"
    l2_7_aggregate_sha       = _aggregate_sha(l2_7_files)       if l2_7_files       else "NONE"

    # 8. Build cross-section input hash
    env_fingerprint = json.dumps(ACTIVE_ENVIRONMENT_FINGERPRINT, sort_keys=True)
    cs_hash, cs_payload = build_cross_section_input_hash(
        universe_snapshot_version=universe_snapshot_version,
        freeze_timestamp=freeze_timestamp_iso,
        l1_artifact_sha=l1_aggregate_sha,
        l1_freeze_prefix_sha="NONE",
        l2_artifact_sha="LEGACY_RS_RATIO", # Transitioning away from direct L2
        l2_6_artifact_sha=l2_6_aggregate_sha,
        l2_6_daily_artifact_sha=l2_6_daily_aggregate_sha,
        l2_7_artifact_sha=l2_7_aggregate_sha,
        environment_fingerprint=env_fingerprint,
        constitution_version=constitution_version,
    )
    code_identity_hash = cs_payload["code_identity_hash"]

    # 9. Freeze prefix guard
    enforce_freeze_prefix(df_ctle, freeze_timestamp_iso)

    # 10. Enforce output sort order
    df_ctle = df_ctle.sort_values(["date", "symbol"]).reset_index(drop=True)

    # 11. Seal artifact
    print("  Writing CTLE artifact...")
    upstream_hashes = {
        "l1_artifact_sha":  l1_aggregate_sha,
        "l2_6_artifact_sha": l2_6_aggregate_sha,
        "l2_6_daily_artifact_sha": l2_6_daily_aggregate_sha,
        "l2_7_artifact_sha": l2_7_aggregate_sha,
    }

    parquet_path, sidecar_path = issue_l4b_artifact(
        df=df_ctle,
        target_dir=target_dir,
        cross_section_input_hash=cs_hash,
        upstream_artifact_hashes=upstream_hashes,
        code_identity_hash=code_identity_hash,
        environment_fingerprint=env_fingerprint,
        constitution_version=constitution_version,
        audit_validated=False,
        freeze_timestamp=freeze_timestamp_iso,
        universe_snapshot_version=universe_snapshot_version,
        sensitivity_registry_version=sensitivity_registry_version,
        execution_registry_hash=registry.get("execution_registry", {}).get("execution_registry_hash", "UNKNOWN"),
        ctle_version="L4B_SCHEMA_v2.0",
        is_production=False,
    )

    print(f"  Artifact: {parquet_path}")
    print(f"  Sidecar:  {sidecar_path}")
    print(f"  Rows:     {len(df_ctle)}")
    print(f"  Symbols:  {sorted(df_ctle['symbol'].unique())}")
    print("--- LAYER-4B COMPLETE ---")


if __name__ == "__main__":
    main()
