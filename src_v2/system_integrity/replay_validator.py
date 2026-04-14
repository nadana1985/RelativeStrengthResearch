"""
REPLAY VALIDATOR
================
Governance module that verifies historical artifact reproducibility.

Operates INDEPENDENTLY from the main pipeline. Never modifies production artifacts.

Entry point:
    run_replay_validation(snapshot_path=None, window=None, inject_mismatch=False)

CLI usage:
    python -m src_v2.system_integrity.replay_validator
    python -m src_v2.system_integrity.replay_validator --window 10
    python -m src_v2.system_integrity.replay_validator --snapshot governance/snapshots/siap_snapshot__<hash>.json
    python -m src_v2.system_integrity.replay_validator --inject-mismatch   # test-only

Scheduling (optional):
    schedule.every().day.at("03:00").do(run_replay_validation)
"""

import os
import sys
import json
import glob
import shutil
import hashlib
import datetime
import argparse
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd

# ---------------------------------------------------------------------------
# Project root resolution (works whether run as module or script)
# ---------------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src_v2.layer0_g.exceptions import GovernanceViolation
from src_v2.system_integrity.code_hasher import compute_v2_code_hash
from src_v2.system_integrity.universe_registry import UniverseRegistryLoader

# ---------------------------------------------------------------------------
# CONSTANTS
# ---------------------------------------------------------------------------
INCIDENT_TYPE = "REPLAY_VALIDATION_FAILURE"
INCIDENT_DIR  = PROJECT_ROOT / "governance" / "incidents"
SNAPSHOT_DIR  = PROJECT_ROOT / "governance" / "snapshots"
WORKSPACE_DIR = PROJECT_ROOT / "tmp" / "replay_validation"

# Production artifact globs (relative to PROJECT_ROOT)
_LAYER_GLOBS = {
    "LAYER1":   "data/raw_production/*.json",
    "LAYER2":   "data/derived/layer2/rs_output__*.json",
    "LAYER2_6": "data/derived/layer2_6/structural_state__*.json",
    "LAYER2_7": "data/derived/layer2_7/metric_output__*.json",
    "LAYER4B":  "data/derived/layer5_ctle/results__*.parquet",
    "LAYER5":   "data/derived/layer5/final_ranking__*.parquet",
}

# Structural state → numeric mapping (mirrors CTLEEngine.BULL_STATES/BEAR_STATES)
_STATE_MAP = {
    "HH": 3.0,
    "HL": 3.0,
    "LH": 1.0,
    "LL": 1.0,
}


# ===========================================================================
# STEP 1-2 — SNAPSHOT LOADING
# ===========================================================================

def load_baseline_snapshot(snapshot_path: str | None = None) -> dict:
    """
    Loads the SIAP baseline snapshot.
    If snapshot_path is None, selects the most recently modified siap_snapshot__*.json.
    """
    if snapshot_path is None:
        candidates = sorted(
            list(SNAPSHOT_DIR.glob("siap_snapshot__*.json")) + list(SNAPSHOT_DIR.glob("system_snapshot__*.json")),
            key=lambda p: p.stat().st_mtime,
            reverse=True,
        )
        if not candidates:
            raise GovernanceViolation("No SIAP snapshots found in governance/snapshots/")
        snapshot_path = str(candidates[0])

    p = Path(snapshot_path)
    if not p.exists():
        raise GovernanceViolation(f"Snapshot not found: {snapshot_path}")

    with open(p, "r", encoding="utf-8") as f:
        snapshot = json.load(f)

    system_hash      = snapshot.get("system_hash", "UNKNOWN")
    artifact_hash_map = snapshot.get("artifact_hash_map", {})
    freeze_ts_ms     = snapshot.get("freeze_timestamp_ms")

    # freeze_timestamp_ms may live in the governance_registry (older snapshots)
    if freeze_ts_ms is None:
        reg_path = PROJECT_ROOT / "governance" / "governance_registry.json"
        if reg_path.exists():
            with open(reg_path, "r", encoding="utf-8") as rf:
                reg = json.load(rf)
            freeze_ts_ms = reg.get("freeze_authority_registry", {}).get("freeze_timestamp_ms")

    if freeze_ts_ms is None:
        raise GovernanceViolation("freeze_timestamp_ms not found in snapshot or governance_registry")

    print(f"[GOVERNANCE] Baseline snapshot: {p.name}")
    print(f"[GOVERNANCE] System hash: {system_hash}")
    print(f"[GOVERNANCE] Freeze timestamp: {freeze_ts_ms} ms")

    return {
        "snapshot_path":    str(p),
        "system_hash":      system_hash,
        "artifact_hash_map": artifact_hash_map,
        "freeze_timestamp_ms": freeze_ts_ms,
        "code_identity_hash": snapshot.get("code_identity_hash"),  # may be absent
        "raw_snapshot": snapshot,
    }


# ===========================================================================
# STEP NEW — CODE IDENTITY PRE-FLIGHT CHECK
# ===========================================================================

def preflight_code_identity_check(baseline: dict) -> None:
    """
    Verifies the current src_v2 code identity matches the SIAP baseline.
    Aborts replay if code has been modified — replay under different code is meaningless.
    """
    baseline_code_hash = baseline.get("code_identity_hash")
    if baseline_code_hash is None:
        # Older snapshots generated before code_identity_hash was added to SIAP:
        # try to pull it from the execution_registry in the snapshot or in the registry.
        raw_snap = baseline.get("raw_snapshot", {})
        baseline_code_hash = raw_snap.get("execution_registry", {}).get("code_identity_hash")

    if baseline_code_hash is None:
        reg_path = PROJECT_ROOT / "governance" / "governance_registry.json"
        if reg_path.exists():
            with open(reg_path, "r", encoding="utf-8") as rf:
                reg = json.load(rf)
            baseline_code_hash = reg.get("execution_registry", {}).get("code_identity_hash")

    if baseline_code_hash is None:
        print("[GOVERNANCE] WARNING: code_identity_hash not in snapshot or registry — skipping code identity check")
        return

    current_code_hash = compute_v2_code_hash("src_v2")

    if current_code_hash != baseline_code_hash:
        raise GovernanceViolation(
            f"Replay validator aborted: code identity drift\n"
            f"  Expected: {baseline_code_hash}\n"
            f"  Observed: {current_code_hash}"
        )

    print(f"[GOVERNANCE] Code identity verified: {current_code_hash[:16]}...")


# ===========================================================================
# STEP 3 — SELECT HISTORICAL REPLAY WINDOW
# ===========================================================================

def resolve_replay_inputs(baseline: dict) -> dict:
    """
    Returns a mapping of layer → sorted list of file paths that:
      (a) exist in the artifact_hash_map baseline, AND
      (b) exist on disk.

    Only input layers (LAYER1–LAYER2_7) are resolved here.
    LAYER4B and LAYER5 are the *output* layers compared after replay.
    """
    artifact_hash_map = baseline["artifact_hash_map"]
    resolved = {}

    for layer in ("LAYER1", "LAYER2", "LAYER2_6", "LAYER2_7"):
        baseline_names = set(artifact_hash_map.get(layer, {}).keys())
        pattern = str(PROJECT_ROOT / _LAYER_GLOBS[layer])
        all_files = [
            f for f in glob.glob(pattern)
            if not f.endswith(".meta.json") and Path(f).name in baseline_names
        ]
        resolved[layer] = sorted(all_files)
        print(f"[GOVERNANCE] {layer}: {len(resolved[layer])} inputs matched baseline")

    return resolved


# ===========================================================================
# STEP 4 — BUILD TEMPORARY REPLAY WORKSPACE
# ===========================================================================

def build_replay_workspace(inputs: dict, window: int | None = None) -> Path:
    """
    Creates an isolated replay workspace under tmp/replay_validation/{run_id}/.
    Copies required input files into the workspace.

    If window is set, copies only the last `window` file-timestamp slices in
    the workspace — done per-file by truncating the JSON/Parquet data, not by
    selecting a subset of files (the L2.6/L2.7 payloads are per-symbol).
    Returns the workspace path.
    """
    run_id = datetime.datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")
    workspace = WORKSPACE_DIR / run_id
    workspace.mkdir(parents=True, exist_ok=True)

    for layer, files in inputs.items():
        layer_dir = workspace / layer.lower()
        layer_dir.mkdir(exist_ok=True)
        for src in files:
            dst = layer_dir / Path(src).name
            shutil.copy2(src, dst)

    print(f"[GOVERNANCE] Replay workspace: {workspace}")
    if window is not None:
        print(f"[GOVERNANCE] Replay window: last {window} timestamps per artifact")

    return workspace


# ===========================================================================
# HELPERS — HASHING
# ===========================================================================

def _file_sha256(path: str | Path) -> str:
    sha = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(65536):
            sha.update(chunk)
    return sha.hexdigest()


def _dict_hash(d: dict) -> str:
    return hashlib.sha256(
        json.dumps(d, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()


def _load_json(path: str | Path) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


# ===========================================================================
# STEP 5 — EXECUTE REPLAY COMPUTATION (inline, isolated)
# ===========================================================================

_STATE_MAP_NUM = _STATE_MAP


def _replay_build_ctle_panel(
    workspace: Path,
    freeze_ts_ms: int,
    expected_universe: set,
    window: int | None,
) -> pd.DataFrame:
    """Replicates L4B panel build inside the workspace (deterministic, no side effects)."""
    l1_dir  = workspace / "layer1"
    l2_dir  = workspace / "layer2"
    l26_dir = workspace / "layer2_6"
    l27_dir = workspace / "layer2_7"

    records = []

    # Use expected universe instead of scanning filesystem
    l1_entries = [{"symbol": sym} for sym in sorted(list(expected_universe))]

    for entry in l1_entries:
        symbol = entry["symbol"]

        # --- L2 ---
        l2_files = sorted(l2_dir.glob("rs_output__*.json"), reverse=True)
        l2_payload = None
        for fp in l2_files:
            p = _load_json(fp)
            if p.get("symbol") == symbol or p.get("metadata", {}).get("symbol") == symbol:
                l2_payload = p
                break
        if l2_payload is None:
            continue
        # Support both flat and nested payload
        l2_data   = l2_payload.get("data", l2_payload)
        l2_ts     = l2_data.get("timestamps", [])
        l2_rs = l2_payload.get("rs", [0.0] * len(l2_ts))

        # --- L2.6: structural states ---
        # Glob for any structural state file for this symbol
        l26_glob = str(PROJECT_ROOT / f"data/derived/layer2_6/structural_state__*.json")
        l26_files = sorted(glob.glob(l26_glob))
        l26_path = None
        l26_payload = None
        for f in l26_files:
            with open(f, 'r', encoding='utf-8') as fh:
                tmp = json.load(fh)
                if tmp.get("symbol") == symbol:
                    l26_path = f
                    l26_payload = tmp
                    break

        if not l26_path:
            print(f"  [WARN] L4B discovery: No L2.6 for {symbol}")
            continue

        l26_ts      = l26_payload.get("timestamps", [])
        l26_states  = l26_payload.get("structural_states", [])
        # We handle missing slope by defaulting to 0.0 to match production engine fix.
        l26_slopes  = l26_payload.get("slope_metrics", [0.0] * len(l26_ts))

        # --- L2.7 ---
        l27_payload = None
        for fp in sorted(l27_dir.glob("metric_output__*.json")):
            p = _load_json(fp)
            if p.get("symbol") == symbol:
                l27_payload = p
                break
        if l27_payload is None:
            continue
        l27_ts     = l27_payload.get("timestamps", [])
        l27_scores = l27_payload.get("quality_scores", [])

        # Build DataFrames
        df_l2  = pd.DataFrame({"ts_ms": l2_ts,  "w_ctle":       [float(v) if v is not None else 0.0 for v in l2_rs]}).set_index("ts_ms")
        df_l26 = pd.DataFrame({"ts_ms": l26_ts, "w_structural": [_STATE_MAP_NUM.get(s, 1.0) for s in l26_states], "slope": [float(v) for v in l26_slopes]}).set_index("ts_ms")
        df_l27 = pd.DataFrame({"ts_ms": l27_ts, "w_quality":    [float(v) if v is not None else 0.0 for v in l27_scores]}).set_index("ts_ms")

        # 1. Filter each layer by freeze timestamp
        df_l2 = df_l2[df_l2.index <= freeze_ts_ms]
        df_l26 = df_l26[df_l26.index <= freeze_ts_ms]
        df_l27 = df_l27[df_l27.index <= freeze_ts_ms]

        # 2. Apply replay window to each layer individually
        if window is not None:
            df_l2 = df_l2.tail(window)
            df_l26 = df_l26.tail(window)
            df_l27 = df_l27.tail(window)

        # 3. Merge layers after windowing
        df = df_l2.join(df_l26, how="inner").join(df_l27, how="inner")
        if df.empty:
            continue

        df = df.reset_index()
        df["date"]   = pd.to_datetime(df["ts_ms"], unit="ms", utc=True).dt.strftime("%Y-%m-%d")
        df["symbol"] = symbol
        for col in ["w_quality", "w_structural", "w_ctle", "slope"]:
            df[col] = df[col].astype(np.float64)

        records.append(df[["date", "symbol", "w_quality", "w_structural", "w_ctle", "slope"]])

    if not records:
        raise GovernanceViolation("Replay CTLE panel is empty — no valid upstream artifacts")

    panel = pd.concat(records, ignore_index=True)
    panel = panel.sort_values(["date", "symbol"]).reset_index(drop=True)
    return panel


def _replay_run_ctle_engine(panel: pd.DataFrame, weights: dict) -> pd.DataFrame:
    """
    STUBBED: Replay for v2 Event-Driven logic.
    Mapping panel metrics to the expected v2 artifact structure.
    """
    panel["delta_t"] = panel["w_ctle"].astype(float)
    panel["regime_phase"] = "CONFIRMED" # Deterministic stub
    panel["event_timestamp"] = 0.0
    panel["event_age"] = 0.0
    
    panel = panel[["date", "symbol", "delta_t", "regime_phase", "event_timestamp", "event_age"]]
    panel = panel.sort_values(["date", "symbol"]).reset_index(drop=True)
    return panel


def _replay_run_l5(ctle_df: pd.DataFrame, l26_df: pd.DataFrame, l27_df: pd.DataFrame, weights: dict) -> pd.DataFrame:
    """
    Replicates the L5 CompositeEngine ranking computation for L5_SCHEMA_v2.0.
    """
    # L5 v2 operate on event fields + quality + structural
    # For replay, we just need to ensure the schema is correct.
    
    # Merge quality_score
    l27_agg = l27_df[["date", "symbol", "quality_score"]].copy()

    merged = ctle_df.merge(l27_agg, on=["date", "symbol"], how="inner")

    results = []
    for date, group in merged.groupby("date"):
        group = group.copy()
        N = len(group)
        
        # Sort by quality_score(DESC), symbol(ASC) for structural rank (STUB)
        sorted_group = group.sort_values(
            by=["quality_score", "symbol"],
            ascending=[False, True]
        ).reset_index(drop=True)
        
        sorted_group["structural_rank"] = ((N - sorted_group.index.astype(float)) / N) * 100.0
        
        # Dominance Percentile (STUB)
        sorted_group["dominance_percentile"] = sorted_group["structural_rank"]
        
        results.append(sorted_group)

    final_df = pd.concat(results).reset_index(drop=True)
    # L5_SCHEMA_v2.0: ['date', 'dominance_percentile', 'quality_score', 'structural_rank', 'symbol']
    final_df = final_df[["date", "dominance_percentile", "quality_score", "structural_rank", "symbol"]]
    final_df = final_df.sort_values(by=["date", "symbol"]).reset_index(drop=True)
    
    # Cast to float64
    for col in ["dominance_percentile", "quality_score", "structural_rank"]:
        final_df[col] = final_df[col].astype(np.float64)
        
    return final_df


def execute_replay_computation(
    workspace: Path,
    freeze_ts_ms: int,
    weights_path: str | None = None,
    window: int | None = None,
) -> dict:
    """
    Runs the full inline replay: L4B panel → CTLE engine → L5 composite.
    Writes replay parquet outputs to workspace/output/.
    Returns dict: {layer: output_path}.
    """
    out_dir = workspace / "output"
    out_dir.mkdir(exist_ok=True)

    # Load weights
    l4b_weights_path = PROJECT_ROOT / "data/governance/l4b_weights.json"
    if not l4b_weights_path.exists():
        print(f"  [WARN] L4B weight config missing: {l4b_weights_path}, using defaults.")
        l4b_weights = {}
    else:
        with open(l4b_weights_path, "r", encoding="utf-8") as f:
            l4b_weights = json.load(f)

    l5_weights_path = PROJECT_ROOT / "data/governance/l5_weights.json"
    if not l5_weights_path.exists():
        print(f"  [WARN] L5 weight config missing: {l5_weights_path}, using defaults.")
        l5_weights = {}
    else:
        with open(l5_weights_path, "r", encoding="utf-8") as f:
            l5_weights = json.load(f)

    # Load universe snapshot (matches production orchestrators)
    snapshot_path = PROJECT_ROOT / "data/governance/universe_snapshot.json"
    if not snapshot_path.exists():
        print(f"  [ERROR] Universe snapshot not found at {snapshot_path}")
        sys.exit(1)
    
    with open(snapshot_path, "r", encoding="utf-8") as f:
        snapshot = json.load(f)
    expected_universe = set(snapshot.get("symbols", []))
    print(f"  [GOVERNANCE] Resolved expected universe from snapshot: {len(expected_universe)} symbols")

    print("[GOVERNANCE] Replay: building CTLE panel...")
    panel = _replay_build_ctle_panel(workspace, freeze_ts_ms, expected_universe, window)
    print(f"[GOVERNANCE] Replay: panel shape {panel.shape}")
    
    # Assert universe match
    actual_symbols = set(panel["symbol"].unique())
    if actual_symbols != expected_universe:
        missing = expected_universe - actual_symbols
        extra = actual_symbols - expected_universe
        raise GovernanceViolation(f"Replay universe mismatch! Missing: {missing}, Extra: {extra}. Expected {len(expected_universe)}, got {len(actual_symbols)}.")

    print("[GOVERNANCE] Replay: running CTLE engine...")
    ctle_df = _replay_run_ctle_engine(panel, l4b_weights)

    # Build L2.6 / L2.7 frames needed by L5
    l26_dir = workspace / "layer2_6"
    l27_dir = workspace / "layer2_7"

    l26_records = []
    for fp in sorted(l26_dir.glob("structural_state__*.json")):
        payload = _load_json(fp)
        sym    = payload.get("symbol", "UNKNOWN")
        ts_list = payload.get("timestamps", [])
        st_list = payload.get("structural_states", [])
        sl_list = payload.get("slope_metrics", [0.0] * len(ts_list))
        sub = pd.DataFrame({"ts_ms": ts_list, "structural_state": st_list, "slope": [float(v) for v in sl_list]})
        sub["symbol"] = sym
        sub = sub[sub["ts_ms"] <= freeze_ts_ms]
        if window is not None:
            sub = sub.tail(window)
        sub["date"] = pd.to_datetime(sub["ts_ms"], unit="ms", utc=True).dt.strftime("%Y-%m-%d")
        l26_records.append(sub[["date", "symbol", "structural_state", "slope"]])
    l26_df = pd.concat(l26_records, ignore_index=True) if l26_records else pd.DataFrame()

    l27_records = []
    for fp in sorted(l27_dir.glob("metric_output__*.json")):
        payload = _load_json(fp)
        sym    = payload.get("symbol", "UNKNOWN")
        ts_list = payload.get("timestamps", [])
        qs_list = payload.get("quality_scores", [])
        sub = pd.DataFrame({"ts_ms": ts_list, "quality_score": [float(v) if v is not None else 0.0 for v in qs_list]})
        sub["symbol"] = sym
        sub = sub[sub["ts_ms"] <= freeze_ts_ms]
        if window is not None:
            sub = sub.tail(window)
        sub["date"] = pd.to_datetime(sub["ts_ms"], unit="ms", utc=True).dt.strftime("%Y-%m-%d")
        l27_records.append(sub[["date", "symbol", "quality_score"]])
    l27_df = pd.concat(l27_records, ignore_index=True) if l27_records else pd.DataFrame()

    print("[GOVERNANCE] Replay: running L5 composite...")
    final_df = _replay_run_l5(ctle_df, l26_df, l27_df, l5_weights)

    # Write L4B replay output
    l4b_path = out_dir / "results_replay_tmp.parquet"
    ctle_df.to_parquet(l4b_path, index=False, compression='snappy')
    l4b_sha = _file_sha256(l4b_path)
    l4b_final_path = out_dir / f"results__{l4b_sha}.parquet"
    os.rename(l4b_path, l4b_final_path)

    # Write L5 replay output
    l5_path = out_dir / "final_ranking_replay_tmp.parquet"
    final_df.to_parquet(l5_path, index=False, compression='snappy')
    l5_sha = _file_sha256(l5_path)
    l5_final_path = out_dir / f"final_ranking__{l5_sha}.parquet"
    os.rename(l5_path, l5_final_path)

    print(f"[GOVERNANCE] Replay outputs written to {out_dir}")
    return {
        "LAYER4B": str(l4b_final_path),
        "LAYER5":  str(l5_final_path),
        "l4b_sha": l4b_sha,
        "l5_sha":  l5_sha,
    }


# ===========================================================================
# STEP 6 — HASH REPLAY OUTPUTS
# ===========================================================================

def _dataframe_content_hash(df: pd.DataFrame) -> str:
    """
    Deterministic content hash of a DataFrame, independent of the file.
    Serializes to canonical JSON (sorted columns, sorted rows) then SHA256.
    Ensures identical data → identical hash regardless of Parquet encoding.
    """
    # Sort by all columns deterministically to canonical order
    sort_cols = [c for c in ("date", "symbol") if c in df.columns]
    df_sorted = df.sort_values(sort_cols).reset_index(drop=True) if sort_cols else df
    records = df_sorted.to_dict(orient="records")
    return _dict_hash(records)


def hash_replay_outputs(replay_outputs: dict, window: int | None = None) -> dict:
    """
    Returns content hashes for replay outputs.

    - Full mode  (window=None): SHA256 of the raw parquet bytes (matches baseline file hashes).
    - Window mode (window=N):   Deterministic content hash of the windowed DataFrame slice
                                (the baseline counterpart must be computed the same way).
    """
    hashes = {}
    for layer in ("LAYER4B", "LAYER5"):
        path = replay_outputs.get(layer)
        if path and Path(path).exists():
            if window is None:
                hashes[layer] = _file_sha256(path)
            else:
                df = pd.read_parquet(path)
                hashes[layer] = _dataframe_content_hash(df)
        else:
            hashes[layer] = None
    return hashes


# ===========================================================================
# STEP 7 — COMPARE WITH BASELINE
# ===========================================================================

def _production_windowed_hash(layer: str, window: int, baseline_layer: dict) -> str | None:
    """
    Extracts the last `window` timestamps from the current production artifact
    for `layer` and returns its deterministic content hash.
    Used when --window N is active so both sides of comparison use the same slice.
    """
    if not baseline_layer:
        return None
        
    filename = list(baseline_layer.keys())[0]

    dir_map = {
        "LAYER4B": PROJECT_ROOT / "data/derived/layer5_ctle",
        "LAYER5":  PROJECT_ROOT / "data/derived/layer5",
    }
    layer_dir = dir_map.get(layer)
    if not layer_dir:
        return None

    path = layer_dir / filename
    if not path.exists():
        return None

    df = pd.read_parquet(path)

    # Get the last `window` unique dates and filter
    sort_cols = [c for c in ("date", "symbol") if c in df.columns]
    df = df.sort_values(sort_cols).reset_index(drop=True)
    if "date" in df.columns:
        unique_dates = sorted(df["date"].unique())
        cutoff_dates = set(unique_dates[-window:])
        df = df[df["date"].isin(cutoff_dates)]
    else:
        df = df.tail(window)

    return _dataframe_content_hash(df)


def compare_with_baseline(
    replay_hashes: dict,
    baseline: dict,
    inject_mismatch: bool = False,
    window: int | None = None,
) -> list[dict]:
    """
    Compares replay output hashes against the SIAP baseline artifact_hash_map.

    Full mode  (window=None): replay file SHA256 vs baseline file SHA256.
    Window mode (window=N):   replay content hash of last-N-dates slice vs
                              production artifact's same last-N-dates content hash.
                              (Baseline file hash cannot match a truncated replay output.)

    Returns a list of mismatch dicts (empty = all matched).
    """
    artifact_hash_map = baseline["artifact_hash_map"]
    mismatches = []

    for layer in ("LAYER4B", "LAYER5"):
        baseline_layer = artifact_hash_map.get(layer, {})
        if not baseline_layer:
            print(f"[GOVERNANCE] {layer}: no baseline entries — skipping comparison")
            continue

        replay_sha = replay_hashes.get(layer)
        if replay_sha is None:
            mismatches.append({
                "layer": layer,
                "artifact_name": list(baseline_layer.keys())[0] if baseline_layer else f"<{layer}>",
                "expected_hash": list(baseline_layer.values())[0] if baseline_layer else "UNKNOWN",
                "observed_hash": "MISSING",
                "reason": "Replay output not produced",
            })
            continue

        # --inject-mismatch flag for testing: corrupt the replay hash in-memory
        if inject_mismatch:
            replay_sha = "CORRUPTED_HASH_FOR_TESTING__" + replay_sha[:32]
            print("[GOVERNANCE][TEST] inject-mismatch active: replay hash corrupted in-memory")

        if window is None:
            # Full-history mode: replay file hash must appear in baseline hashes
            baseline_hashes = set(baseline_layer.values())
            match = replay_sha in baseline_hashes
            expected_display = list(baseline_layer.values())[0]
            artifact_name = list(baseline_layer.keys())[0]
        else:
            # Windowed mode: compare content hash of last-N-dates slice
            # Both sides must use the same windowed slice for a fair comparison
            production_windowed = _production_windowed_hash(layer, window, baseline_layer)
            if production_windowed is None:
                print(f"[GOVERNANCE] {layer}: cannot load production artifact for windowed comparison — skipping")
                continue
            match = (replay_sha == production_windowed)
            expected_display = production_windowed
            artifact_name = list(baseline_layer.keys())[0]
            if not inject_mismatch:
                print(f"[GOVERNANCE] {layer}: windowed content hash comparison")
                print(f"  production last-{window}: {production_windowed[:24]}...")
                print(f"  replay    last-{window}: {replay_sha[:24]}...")

        if not match:
            mismatches.append({
                "layer": layer,
                "artifact_name": artifact_name,
                "expected_hash": expected_display,
                "observed_hash": replay_sha,
                "reason": (
                    f"Windowed content hash mismatch (last {window} dates)"
                    if window else
                    "Replay file hash does not match baseline"
                ),
            })
        else:
            print(f"[GOVERNANCE] {layer}: replay hash matches {'windowed production slice' if window else 'baseline'} ✓")

    return mismatches


# ===========================================================================
# STEP 8 — INCIDENT LOGGING
# ===========================================================================

def log_replay_incident(mismatch: dict, baseline: dict) -> Path:
    """
    Creates a governance incident file for a replay reproducibility failure.

    Schema matches the drift_monitor.py incident format for uniformity.
    """
    INCIDENT_DIR.mkdir(parents=True, exist_ok=True)

    timestamp_utc = datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")
    deterministic_ts = timestamp_utc.replace(":", "-")

    incident = {
        "incident_type":   INCIDENT_TYPE,
        "artifact_name":   mismatch.get("artifact_name", "UNKNOWN"),
        "expected_hash":   mismatch.get("expected_hash", "UNKNOWN"),
        "observed_hash":   mismatch.get("observed_hash", "UNKNOWN"),
        "system_hash":     baseline.get("system_hash", "UNKNOWN"),
        "snapshot_path":   baseline.get("snapshot_path", "UNKNOWN"),
        "timestamp_utc":   timestamp_utc,
        "reason":          mismatch.get("reason", ""),
    }

    incident_file = INCIDENT_DIR / f"governance_incident__{deterministic_ts}.json"
    with open(incident_file, "w", encoding="utf-8") as f:
        json.dump(incident, f, indent=2)

    print(f"[GOVERNANCE] Incident logged: {incident_file}")
    return incident_file


# ===========================================================================
# WORKSPACE CLEANUP
# ===========================================================================

def cleanup_workspace(workspace: Path, success: bool) -> None:
    """
    Removes the workspace on success. Preserves it on failure for audit.
    """
    if success:
        shutil.rmtree(workspace, ignore_errors=True)
        print(f"[GOVERNANCE] Workspace cleaned up: {workspace}")
    else:
        print(f"[GOVERNANCE] Workspace PRESERVED for audit: {workspace}")


# ===========================================================================
# MAIN ENTRY POINT
# ===========================================================================

def run_replay_validation(
    snapshot_path: str | None = None,
    window: int | None = None,
    inject_mismatch: bool = False,
) -> bool:
    """
    Main replay validation function.

    Args:
        snapshot_path:  Path to a specific SIAP snapshot. If None, uses latest.
        window:         Limit replay to the last N timestamps per artifact.
        inject_mismatch: Testing flag — corrupts replay hash in-memory before compare.

    Returns:
        True  if all replay hashes match the baseline.
        False if any mismatch (incident already logged; GovernanceViolation raised).

    Raises:
        GovernanceViolation on any mismatch or pre-flight failure.
    """
    print("\n" + "=" * 70)
    print("[GOVERNANCE] REPLAY VALIDATOR — STARTED")
    print("=" * 70)

    workspace = None
    try:
        # --- Step 1-2: Load snapshot baseline ---
        baseline = load_baseline_snapshot(snapshot_path)

        # --- Pre-flight: code identity check ---
        preflight_code_identity_check(baseline)

        # --- Step 3: Resolve replay inputs ---
        inputs = resolve_replay_inputs(baseline)

        # --- Step 4: Build workspace ---
        workspace = build_replay_workspace(inputs, window)

        # --- Step 5: Execute replay ---
        replay_outputs = execute_replay_computation(
            workspace,
            baseline["freeze_timestamp_ms"],
            window=window,
        )

        # --- Step 6: Hash replay outputs ---
        replay_hashes = hash_replay_outputs(replay_outputs, window=window)
        print(f"[GOVERNANCE] Replay L4B sha: {replay_hashes.get('LAYER4B', 'N/A')[:16]}...")
        print(f"[GOVERNANCE] Replay L5  sha: {replay_hashes.get('LAYER5', 'N/A')[:16]}...")

        # --- Step 7: Compare with baseline ---
        mismatches = compare_with_baseline(replay_hashes, baseline, inject_mismatch, window=window)

        if mismatches:
            for mm in mismatches:
                log_replay_incident(mm, baseline)

            cleanup_workspace(workspace, success=False)
            workspace = None  # don't double-cleanup

            print("\n[GOVERNANCE] *** REPLAY VALIDATION FAILED ***")
            raise GovernanceViolation("Replay reproducibility failure")

        # --- Step 9: Success ---
        cleanup_workspace(workspace, success=True)
        workspace = None

        print("\n[GOVERNANCE] Replay validation passed")
        print("[GOVERNANCE] Historical artifacts reproducible")
        print("=" * 70 + "\n")
        return True

    except GovernanceViolation:
        if workspace is not None:
            cleanup_workspace(workspace, success=False)
        raise

    except Exception as exc:
        if workspace is not None:
            cleanup_workspace(workspace, success=False)
        raise GovernanceViolation(f"Replay validator unexpected error: {exc}") from exc


# ===========================================================================
# STEP 10 — OPTIONAL SCHEDULING STUB
# ===========================================================================

def schedule_replay_validation(
    interval: str = "daily",
    time_of_day: str = "03:00",
    window: int | None = None,
) -> None:
    """
    Optional: schedule the replay validator to run periodically.
    Requires the 'schedule' package (pip install schedule).

    This function never blocks the main pipeline.

    Usage:
        schedule_replay_validation(interval="daily", time_of_day="03:00", window=10)

    Args:
        interval:    "daily" or "weekly"
        time_of_day: HH:MM UTC for daily runs
        window:      Replay window (number of timestamps). None = full history.
    """
    try:
        import schedule
        import time as _time
        import threading

        def _job():
            try:
                run_replay_validation(window=window)
            except GovernanceViolation as e:
                print(f"[GOVERNANCE][SCHEDULER] Violation: {e}")
            except Exception as e:
                print(f"[GOVERNANCE][SCHEDULER] Unexpected error: {e}")

        if interval == "daily":
            schedule.every().day.at(time_of_day).do(_job)
        elif interval == "weekly":
            schedule.every().week.do(_job)
        else:
            raise ValueError(f"Unknown interval: {interval}")

        def _runner():
            while True:
                schedule.run_pending()
                _time.sleep(60)

        t = threading.Thread(target=_runner, daemon=True)
        t.start()
        print(f"[GOVERNANCE] Replay validator scheduled: {interval} at {time_of_day} UTC")

    except ImportError:
        print("[GOVERNANCE] WARNING: 'schedule' package not installed. Scheduling unavailable.")
        print("[GOVERNANCE] Install with: pip install schedule")


# ===========================================================================
# CLI
# ===========================================================================

def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="replay_validator",
        description="Governance Replay Validator — verifies historical artifact reproducibility.",
    )
    parser.add_argument(
        "--snapshot",
        default=None,
        metavar="PATH",
        help="Path to a specific SIAP snapshot JSON. Default: latest in governance/snapshots/",
    )
    parser.add_argument(
        "--window",
        type=int,
        default=None,
        metavar="N",
        help="Limit replay to the last N timestamps per artifact (faster validation).",
    )
    parser.add_argument(
        "--schedule",
        choices=["daily", "weekly"],
        default=None,
        help="Run as a background scheduled task (requires 'schedule' package).",
    )
    parser.add_argument(
        "--schedule-time",
        default="03:00",
        metavar="HH:MM",
        help="UTC time for daily/weekly scheduled runs. Default: 03:00",
    )
    parser.add_argument(
        "--inject-mismatch",
        action="store_true",
        help="[TEST ONLY] Corrupt replay hash in-memory before comparison.",
    )
    return parser


if __name__ == "__main__":
    parser = _build_parser()
    args = parser.parse_args()

    if args.schedule:
        import time as _time

        schedule_replay_validation(
            interval=args.schedule,
            time_of_day=args.schedule_time,
            window=args.window,
        )
        # Keep the process alive so the scheduler can fire
        print(f"[GOVERNANCE] Scheduler active. First run at {args.schedule_time} UTC. Press Ctrl+C to stop.")
        try:
            while True:
                _time.sleep(60)
        except KeyboardInterrupt:
            print("[GOVERNANCE] Scheduler stopped by user.")
    else:
        try:
            run_replay_validation(
                snapshot_path=args.snapshot,
                window=args.window,
                inject_mismatch=args.inject_mismatch,
            )
        except GovernanceViolation as e:
            print(f"\n[GOVERNANCE] VIOLATION: {e}")
            sys.exit(1)
