import os
import json
import logging
from functools import lru_cache
from typing import List, Dict, Any, Optional

logger = logging.getLogger("L6_LINKER")

import hashlib
import glob
import pandas as pd
from src_v2.ux_read_model.data_loader import DataLoader

class ResolutionError(Exception):
    pass

class GovernanceViolationError(Exception):
    pass

class RSStructureLinker:
    def __init__(self, project_root: str):
        self.project_root = project_root
        self.registry = self._load_registry()
        self.snapshot = self._load_snapshot()
        self.loader = DataLoader(self.project_root, self.snapshot) # Unified Source of Truth
        self._symbol_index: Dict[str, Dict[str, str]] = {} # layer -> {symbol -> filename}
        self._build_symbol_index()

    def _load_registry(self) -> Dict[str, Any]:
        """Loads the authoritative governance registry."""
        registry_path = os.path.join(self.project_root, "governance", "governance_registry.json")
        if not os.path.exists(registry_path):
            raise RuntimeError(f"FATAL: Governance registry not found at {registry_path}")
            
        with open(registry_path, "r", encoding="utf-8") as f:
            return json.load(f)

    def _load_snapshot(self) -> Dict[str, Any]:
        """Loads the active governance snapshot referenced in the registry."""
        snapshot_rel_path = self.registry.get("governance_state", {}).get("activation_snapshot")
        if not snapshot_rel_path:
            raise RuntimeError("FATAL: No activation snapshot found in governance registry.")
        
        snapshot_path = os.path.join(self.project_root, snapshot_rel_path)
        if not os.path.exists(snapshot_path):
            raise RuntimeError(f"FATAL: Activation snapshot not found at {snapshot_path}")

        logger.info(f"Loading authoritative snapshot: {snapshot_rel_path}")
        with open(snapshot_path, "r", encoding="utf-8") as f:
            return json.load(f)

    def _build_symbol_index(self):
        """
        CRITICAL: Builds an O(1) symbol -> filename mapping from the snapshot.
        Enforces that ONLY snapshot-governed artifacts are accessible.
        """
        logger.info("Building authoritative symbol index from snapshot...")
        artifact_map = self.snapshot.get("artifact_hash_map", {})
        
        # We index major layers required for L6 alignment
        # IMPORTANT: These keys match EXHIBIT A (the Snapshot artifact_hash_map keys)
        layers_to_index = ["LAYER1", "LAYER2", "LAYER2_6", "LAYER2_7", "LAYER2_8"]
        
        for layer in layers_to_index:
            layer_files = artifact_map.get(layer, {})
            self._symbol_index[layer] = {}
            
            stage_conf = self.registry.get("stage_registry", {}).get(layer)
            if not stage_conf:
                logger.warning(f"No stage configuration found for {layer} in registry.")
                continue
                
            dir_path = os.path.join(self.project_root, stage_conf["artifact_path"])
            logger.info(f"Indexing {layer} from {dir_path} ({len(layer_files)} files)")
            
            for filename in layer_files.keys():
                # For LAYER1, symbol is in the filename (S__H.json)
                if layer == "LAYER1":
                    symbol = filename.split("__")[0]
                    self._symbol_index[layer][symbol] = filename
                    continue
                
                # For derived layers, we must check the artifact content as filenames are hash-only
                full_path = os.path.join(dir_path, filename)
                if os.path.exists(full_path):
                    try:
                        with open(full_path, "r", encoding="utf-8") as f:
                            # Authority: Load JSON to ensure 100% symbol accuracy
                            # Scale is ~400 files of ~64KB, which is well within startup budgets
                            data = json.load(f)
                            # Handle both top-level and sidecar-nested symbols
                            symbol = data.get("symbol") or data.get("sidecar", {}).get("symbol")
                            if symbol:
                                self._symbol_index[layer][symbol] = filename
                            else:
                                logger.warning(f"No symbol found in governed artifact: {filename}")
                    except Exception as e:
                        logger.warning(f"Failed to index {filename}: {e}")
                else:
                    # This happens if the disk was partially wiped post-snapshot
                    logger.debug(f"Governed artifact missing on disk: {full_path}")

        logger.info(f"Symbol index completed. Active layers: {list(self._symbol_index.keys())}")

    def validate_hash_consistency(self, layer: str, provided_hash: str):
        """
        Enforces that the requested hash matches the ACTIVE governance hash for a LAYER.
        (Note: For individual files, they are resolved via the snapshot's file hashes).
        """
        active_hash = self.registry.get("artifact_hash_map", {}).get(layer)
        if not active_hash:
             # Fallback to map common L6 keys to registry keys
             key_map = {"RS_L2": "RS_L2", "STRUCTURAL_L2_DAILY": "STRUCTURAL_L2_6"}
             active_hash = self.registry.get("artifact_hash_map", {}).get(key_map.get(layer))

        if not active_hash:
            raise GovernanceViolationError(f"Layer {layer} not found in governance registry.")
        
        if active_hash != provided_hash:
            raise GovernanceViolationError(
                f"Registry Violation: Requested hash {provided_hash} for {layer} "
                f"does not match active hash {active_hash}."
            )

    def resolve_symbol_artifact(self, layer: str, symbol: str, target_hash: Optional[str] = None) -> str:
        """
        Registry-driven O(1) symbol -> artifact resolution.
        Translates business keys (RS_L2) to storage keys (LAYER2).
        """
        # Mapping from business/API keys to storage/snapshot keys
        key_map = {
            "RS_L2": "LAYER2",
            "STRUCTURAL_L2_DAILY": "LAYER2_6",
            "STRUCTURAL_L2_6": "LAYER2_6",
            "EXTREMES_L2_8": "LAYER2_8"
        }
        resolved_layer = key_map.get(layer, layer)
        
        filename = self._symbol_index.get(resolved_layer, {}).get(symbol)
        
        if not filename:
             raise ResolutionError(f"No snapshot-governed artifact found for symbol '{symbol}' in layer '{resolved_layer}' (mapped from '{layer}').")
             
        layer_conf = self.registry.get("stage_registry", {}).get(resolved_layer)
        if not layer_conf:
            raise ResolutionError(f"Layer configuration missing for '{resolved_layer}'.")
            
        full_path = os.path.join(self.project_root, layer_conf["artifact_path"], filename)
        
        if not os.path.exists(full_path):
             raise ResolutionError(f"Artifact file missing on disk: {full_path}")
             
        return full_path

    def get_aligned_data(self, symbol: str, start_ts: Optional[int], end_ts: Optional[int], 
                         l2_hash: str, l26_hash: str, 
                         include_ctle: bool = False, l4b_hash: Optional[str] = None) -> Dict[str, Any]:
        """
        Main structural state fetcher with strict index-aligned validation.
        Uses pandas for a pure, deterministic index join.
        """
        # 1. Loading & Alignment
        l2_path = self.resolve_symbol_artifact("RS_L2", symbol, l2_hash)
        l26_path = self.resolve_symbol_artifact("STRUCTURAL_L2_6", symbol, l26_hash)
        
        with open(l2_path, 'r', encoding='utf-8') as f:
            l2_data = json.load(f)
        with open(l26_path, 'r', encoding='utf-8') as f:
            l26_data = json.load(f)

        # Build DataFrames for pure alignment
        daily_grid = pd.DataFrame({
            "timestamp": l2_data["timestamps"],
            "rs": l2_data["rs"]
        })
        daily_grid["date"] = pd.to_datetime(daily_grid["timestamp"], unit="ms")
        daily_grid["symbol"] = symbol

        weekly_df = pd.DataFrame({
            "weekly_date": pd.to_datetime(l26_data["timestamps"], unit="ms"),
            "symbol": symbol,
            "structural_state": l26_data["structural_states"],
            "event": l26_data.get("events"),
            "open_rs": l26_data.get("open"),
            "high_rs": l26_data.get("high"),
            "low_rs": l26_data.get("low"),
            "close_rs": l26_data.get("close")
        })

        # Hardening: Timestamp Monotonicity Enforcement
        if not daily_grid["timestamp"].is_monotonic_increasing:
            raise GovernanceViolationError(f"Temporal Integrity Violation: L2 timestamps are not monotonic for {symbol}.")
        if not weekly_df["weekly_date"].is_monotonic_increasing:
            raise GovernanceViolationError(f"Temporal Integrity Violation: L2.6 timestamps are not monotonic for {symbol}.")

        # 2. Unified Systemic Alignment
        # This replaces the legacy ffill logic with a single source of truth
        aligned_df = self.loader.align_structural_states_systemic(daily_grid, weekly_df)
        
        # Domain Guard: Ensure only certified states exist after projection
        CERTIFIED_STATES = {"HH", "HL", "LH", "LL", "UNDEFINED"}
        actual_states = set(aligned_df["structural_state"].unique())
        if not actual_states.issubset(CERTIFIED_STATES):
            raise GovernanceViolationError(
                f"State Domain Violation for {symbol}: Projections contains invalid states: {actual_states - CERTIFIED_STATES}"
            )

        # 2. CTLE Enrichment (Optional)
        if include_ctle and l4b_hash:
            try:
                # The artifact filename on disk is results__<hash>.parquet
                l4b_path = os.path.join(self.project_root, "data", "derived", "layer5_ctle", f"results__{l4b_hash}.parquet")
                if not os.path.exists(l4b_path):
                    logger.warning(f"CTLE artifact missing: {l4b_path}. Skipping CTLE enrichment.")
                else:
                    ctle_df = pd.read_parquet(l4b_path)
                    ctle_df = ctle_df[ctle_df["symbol"] == symbol]
                    
                    if not ctle_df.empty:
                        # Convert CTLE 'date' string to timestamp for deterministic align
                        # Most CTLE artifacts use 'date' (YYYY-MM-DD); we align to daily start
                        if 'date' in ctle_df.columns:
                            ctle_df["timestamp"] = pd.to_datetime(ctle_df["date"]).view('int64') // 10**6
                        
                        # Merge CTLE context (delta_t, regime_phase)
                        # We use a left join on the already aligned_df
                        cols_to_keep = ["timestamp", "delta_t", "regime_phase"]
                        if all(c in ctle_df.columns for c in cols_to_keep):
                            aligned_df = aligned_df.merge(ctle_df[cols_to_keep], on="timestamp", how="left")
            except Exception as e:
                logger.error(f"Failed to enrich CTLE data: {str(e)}")
                # Continue without CTLE rather than failing the whole request
            if "timestamp" not in ctle_df.columns and "date" in ctle_df.columns:
                aligned_df["date_str"] = pd.to_datetime(aligned_df["timestamp"], unit='ms').dt.strftime('%Y-%m-%d')
                aligned_df = pd.merge(
                    aligned_df,
                    ctle_df[["date", "delta_t", "regime_phase"]],
                    left_on="date_str",
                    right_on="date",
                    how="left"
                ).drop(columns=["date_str", "date"])
            else:
                # Direct merge if timestamp exists
                join_col = "timestamp" if "timestamp" in ctle_df.columns else "ts_ms"
                aligned_df = pd.merge(
                    aligned_df,
                    ctle_df[[join_col, "delta_t", "regime_phase"]],
                    left_on="timestamp",
                    right_on=join_col,
                    how="left"
                ).drop(columns=[join_col] if join_col != "timestamp" else [])

        # 3. Filtering by window
        if start_ts or end_ts:
            mask = True
            if start_ts: mask &= (aligned_df["timestamp"] >= start_ts)
            if end_ts: mask &= (aligned_df["timestamp"] <= end_ts)
            aligned_df = aligned_df[mask].copy()

        if len(aligned_df) == 0:
            raise ValueError(f"No data available in requested window for {symbol}.")

        combined_data = aligned_df.to_dict(orient="records")

        return {
            "data": combined_data,
            "meta": {
                "symbol": symbol,
                "l2_hash": l2_hash,
                "l26_hash": l26_hash,
                "l4b_hash": l4b_hash if include_ctle else None,
                "count": len(combined_data),
                "current_state": combined_data[-1]["structural_state"] if combined_data else "UNDEFINED",
                "full_span": [int(daily_grid["timestamp"].iloc[0]), int(daily_grid["timestamp"].iloc[-1])] if not daily_grid.empty else [0, 0]
            }
        }
