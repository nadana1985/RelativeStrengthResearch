import os
import json
import logging
import traceback
from datetime import datetime, timezone
from typing import Optional, List, Dict
import pandas as pd

from fastapi import FastAPI, HTTPException, Request, Response, status, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from functools import lru_cache

# Internal imports from L6 Read Model logic
from src_v2.ux_read_model.projection_engine import ProjectionEngine
from src_v2.ux_read_model.views import ViewsGenerator
from src_v2.ux_read_model.linker import RSStructureLinker, GovernanceViolationError, ResolutionError
from src_v2.ux_read_model.serialization import SafeJSONResponse
from src_v2.layer6.extractors.hh_transition_extractor import extract_hh_transitions

# Logging setup for startup visibility
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("L6_SERVER")

app = FastAPI(
    title="L6 Read Model (Governed)",
    default_response_class=SafeJSONResponse
)

# CORS lockdown
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["GET"],
    allow_headers=["*"],
)

# Global singleton storage
class ServerState:
    engine: Optional[ProjectionEngine] = None
    views: Optional[ViewsGenerator] = None
    linker: Optional[RSStructureLinker] = None
    artifacts_loaded: bool = False
    l5_hash: str = ""
    l2_hash: str = ""
    l26_hash: str = ""
    l27_hash: str = ""
    l4b_hash: str = ""
    l28_hash: str = ""
    # Governance Metadata
    governance_state: str = "INACTIVE"
    system_hash: str = ""
    snapshot_path: str = ""
    freeze_date_utc: str = ""

state = ServerState()

def check_governance_active():
    """
    Dependency guard for all governed endpoints.
    """
    if state.governance_state != "ACTIVE":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={
                "error": "Governance Violation",
                "message": f"System state is {state.governance_state}. API access requires ACTIVE status.",
                "system_hash": state.system_hash
            }
        )

def validate_lineage_and_load():
    """ 
    CRITICAL: Enforces artifact version consistency via governance registry and snapshot.
    """
    project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
    registry_path = os.path.join(project_root, "governance", "governance_registry.json")
    
    if not os.path.exists(registry_path):
        raise RuntimeError(f"FATAL: Governance registry not found at {registry_path}")
        
    with open(registry_path, "r", encoding="utf-8") as f:
        registry = json.load(f)
        
    # 1. Governance State & Metadata
    state.governance_state = registry.get("governance_state", {}).get("state", "INACTIVE")
    state.system_hash = registry.get("governance_state", {}).get("activation_system_hash", "UNKNOWN")
    state.snapshot_path = registry.get("governance_state", {}).get("activation_snapshot", "MISSING")
    state.freeze_date_utc = registry.get("freeze_authority_registry", {}).get("freeze_date_utc", "UNKNOWN")

    # 2. Hash Discovery (Updated to canonical registry keys)
    l5_hash = registry.get("artifact_hash_map", {}).get("LAYER5")
    l2_hash = registry.get("artifact_hash_map", {}).get("RS_L2")
    # Note: Using STRUCTURAL_L2_6 as the authoritative daily source for L6 resolution
    l26_hash = registry.get("artifact_hash_map", {}).get("STRUCTURAL_L2_6")
    l27_hash = registry.get("artifact_hash_map", {}).get("METRIC_L2_7")
    l4b_hash = registry.get("artifact_hash_map", {}).get("LAYER4B")
    l28_hash = registry.get("artifact_hash_map", {}).get("EXTREMES_L2_8")
    
    if not all([l5_hash, l2_hash, l26_hash, l27_hash, l4b_hash, l28_hash]):
        raise RuntimeError("FATAL: Mandatory hashes missing from governance registry.")

    # 3. Snapshot Consistency Assertion
    snapshot_data = None
    if state.snapshot_path:
        full_snapshot_path = os.path.join(project_root, state.snapshot_path)
        if os.path.exists(full_snapshot_path):
            with open(full_snapshot_path, "r", encoding="utf-8") as f:
                snapshot_data = json.load(f)
                snapshot_hash = snapshot_data.get("system_hash")
                if snapshot_hash != state.system_hash:
                    raise RuntimeError(
                        f"FATAL: Governance Drift Detected! Registry hash ({state.system_hash}) "
                        f"!= Snapshot hash ({snapshot_hash})"
                    )
                logger.info(f"Governance Seal Verified: {state.system_hash}")

    logger.info(f"Loading L5 artifact (Authoritative Hash): {l5_hash}")
    
    # Paths for L5 artifacts
    l5_parquet = os.path.join(project_root, "data", "derived", "layer5", f"final_ranking__{l5_hash}.parquet")
    
    if not os.path.exists(l5_parquet):
        raise RuntimeError(f"FATAL: L5 artifact file missing for hash {l5_hash}")
        
    # Initialize Engine & Views
    l26_dir = os.path.join(project_root, "data", "derived", "layer2_6")
    l27_dir = os.path.join(project_root, "data", "derived", "layer2_7")
    
    try:
        logger.info("Initializing ProjectionEngine (Registry-Driven)...")
        state.engine = ProjectionEngine(project_root, snapshot_data)
        l6_df = state.engine.run(
            l5_path=l5_parquet, 
            l2_7_dir=l27_dir, 
            l2_6_dir=l26_dir,
            l5_hash=l5_hash,
            l27_hash=l27_hash,
            l26_hash=l26_hash
        )
        
        logger.info("Generating Search Views...")
        state.views = ViewsGenerator(l6_df)
        
        state.l5_hash = l5_hash
        state.l2_hash = l2_hash
        state.l26_hash = l26_hash
        state.l4b_hash = l4b_hash
        state.l28_hash = l28_hash
        state.artifacts_loaded = True
        
        logger.info("Initializing RSStructureLinker (Registry-Driven)...")
        state.linker = RSStructureLinker(project_root)
        
        logger.info("L6 Read Model Initialized & Governed.")
        
    except Exception as e:
        logger.error(f"Failed to initialize L6 engine: {str(e)}")
        logger.error(traceback.format_exc())
        raise RuntimeError(f"L6 Engine Failure: {str(e)}")

@app.on_event("startup")
async def startup_event():
    validate_lineage_and_load()

def to_date(ts: int) -> str:
    """Standardized date derivation (UTC)."""
    return datetime.fromtimestamp(ts / 1000, tz=timezone.utc).strftime("%Y-%m-%d")

def build_heatmap_from_aligned(rows: List[Dict]) -> List[Dict]:
    """
    Builds structural heatmap cells with transition detection and null-safe CTLE context.
    """
    cells = []
    prev_state = None

    for i, row in enumerate(rows):
        state = row["structural_state"]
        is_transition = False if i == 0 else (state != prev_state)

        cell = {
            "timestamp": row["timestamp"],
            "date": to_date(row["timestamp"]),
            "state": state,
            "is_transition": is_transition,
            "event": row.get("event"),
            "ohlc": {
                "open": row["open_rs"],
                "high": row["high_rs"],
                "low": row["low_rs"],
                "close": row["close_rs"]
            },
            "ctle": {
                "delta_t": row.get("delta_t") if pd.notna(row.get("delta_t")) else None,
                "phase": row.get("regime_phase") if pd.notna(row.get("regime_phase")) else None
            }
        }
        cells.append(cell)
        prev_state = state

    return cells

@app.get("/api/v1/l6/heatmap/{symbol}")
async def get_heatmap(symbol: str, _ = Depends(check_governance_active)):
    """
    Structural Heatmap View.
    Integrates L2.6 structural states and L4B CTLE metadata.
    """
    if not state.linker:
        raise HTTPException(status_code=503, detail="System not fully initialized.")

    try:
        # Load index-aligned data (L2 + L2.6 + L4B)
        # Using authoritative hashes from ServerState
        aligned = state.linker.get_aligned_data(
            symbol=symbol,
            start_ts=None,
            end_ts=None,
            l2_hash=state.l2_hash,
            l26_hash=state.l26_hash,
            include_ctle=True,
            l4b_hash=state.l4b_hash
        )

        cells = build_heatmap_from_aligned(aligned["data"])

        return {
            "data": {
                "symbol": symbol,
                "resolution": "daily",
                "cells": cells
            },
            "meta": {
                "l2_hash": aligned["meta"]["l2_hash"],
                "l26_hash": aligned["meta"]["l26_hash"],
                "l4b_hash": aligned["meta"].get("l4b_hash"),
                "system_hash": state.system_hash
            }
        }

    except ResolutionError as e:
        logger.warning(f"Heatmap missing artifact: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Heatmap Fetch Error [{symbol}]: {str(e)}")
        logger.error(traceback.format_exc())
        raise HTTPException(
            status_code=500,
            detail=f"Internal Server Error: {str(e)}"
        )

@app.get("/api/v1/l6/health")
async def health_check():
    """
    Standard health check enriched with governance metadata for UI integrity witness.
    """
    return {
        "status": "ok" if state.artifacts_loaded else "error",
        "governance_state": state.governance_state,
        "system_hash": state.system_hash,
        "activation_snapshot": state.snapshot_path,
        "freeze_date_utc": state.freeze_date_utc,
        "artifacts": {
            "l2_hash": state.l2_hash,
            "l26_hash": state.l26_hash,
            "l5_hash": state.l5_hash,
            "l4b_hash": state.l4b_hash,
            "l28_hash": state.l28_hash
        }
    }

@app.get("/api/v1/l6/year/{year}")
async def get_year(year: int, _ = Depends(check_governance_active)):
    # Validation
    if year < 2010 or year > 2030:
        raise HTTPException(status_code=400, detail="Invalid year range.")
    if not state.views:
        raise HTTPException(status_code=503, detail="Views generator not initialized.")
    return state.views.get_year_view(year)

@app.get("/api/v1/l6/month/{year}/{month}")
async def get_month(year: int, month: int, _ = Depends(check_governance_active)):
    # Validation
    if month < 1 or month > 12:
        raise HTTPException(status_code=400, detail="Invalid month (1-12).")
    if not state.views:
        raise HTTPException(status_code=503, detail="Views generator not initialized.")
    return state.views.get_month_view(year, month)

@app.get("/api/v1/l6/day/{date}")
async def get_day(date: str, _ = Depends(check_governance_active)):
    # Validation
    try:
        datetime.strptime(date, "%Y-%m-%d")
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid date format (YYYY-MM-DD).")
        
    if not state.views:
        raise HTTPException(status_code=503, detail="Views generator not initialized.")
    return state.views.get_day_view(date)

# --- RS Structure Endpoints ---

@lru_cache(maxsize=1024)
def get_rs_structure_cached(symbol: str, start: Optional[int], end: Optional[int], l2_hash: str, l26_hash: str):
    """
    Cached alignment engine. 
    Key includes layer hashes to ensure automatic invalidation on registry updates.
    """
    if not state.linker:
        raise HTTPException(status_code=503, detail="Linker not initialized.")
    return state.linker.get_aligned_data(symbol, start, end, l2_hash, l26_hash)

@lru_cache(maxsize=1024)
def get_structure_events_cached(symbol: str, l26_hash: str):
    """
    Cached HH transition extraction. 
    Strictly anchored in the governed L2.6 artifact.
    """
    if not state.linker:
        raise HTTPException(status_code=503, detail="Linker not initialized.")
        
    # 1. Resolve & Load L2.6 Artifact
    try:
        l26_path = state.linker.resolve_symbol_artifact("STRUCTURAL_L2_6", symbol, l26_hash)
        with open(l26_path, 'r', encoding='utf-8') as f:
            l26_data = json.load(f)
            
        # 2. Extract Transitions (Ensuring UTC alignment)
        return extract_hh_transitions(l26_data)
        
    except Exception as e:
        logger.error(f"Structure Event Extraction Error [{symbol}]: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error extracting structural transitions.")

@app.get("/api/v1/l6/asset/structure_events/{symbol}")
async def get_structure_events(
    symbol: str, 
    l26_hash: str = "", 
    _ = Depends(check_governance_active)
):
    """
    Returns high-resolution HH/HL/LH/LL transition events.
    Requires authoritative hash for STRUCTURAL_L2_6.
    """
    if not l26_hash:
        raise HTTPException(status_code=400, detail="Missing mandatory l26_hash.")
    
    if not state.linker:
        raise HTTPException(status_code=503, detail="System not fully initialized.")

    try:
        # 1. Registry Guard
        state.linker.validate_hash_consistency("STRUCTURAL_L2_6", l26_hash)
        
        # 2. Fetch data
        return get_structure_events_cached(symbol, l26_hash)
        
    except GovernanceViolationError as e:
        raise HTTPException(status_code=403, detail=str(e))
    except ResolutionError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"V2 Structure Events Error [{symbol}]: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error fetching V2 structural events.")

from src_v2.ux_read_model.adapters import map_to_rs_structure_ui_contract

@app.get("/api/v1/l6/asset/rs_structure/{symbol}")
async def get_rs_structure(
    symbol: str, 
    start: Optional[int] = None, 
    end: Optional[int] = None, 
    l2_hash: str = "", 
    l26_hash: str = "",
    include_ctle: bool = False,
    l4b_hash: Optional[str] = None,
    _ = Depends(check_governance_active)
):
    """
    Returns aligned Daily RS + Weekly Structural State.
    Requires authoritative layer hashes for validation.
    """
    if not l2_hash or not l26_hash:
        raise HTTPException(status_code=400, detail="Missing mandatory l2_hash or l26_hash.")
    
    if not state.linker:
        raise HTTPException(status_code=503, detail="System not fully initialized.")

    try:
        # 1. Registry Guard
        state.linker.validate_hash_consistency("RS_L2", l2_hash)
        state.linker.validate_hash_consistency("STRUCTURAL_L2_6", l26_hash)
        
        # 2. Fetch data (Registry-Safe Cache)
        # We retrieve the pure Read Model data
        result = get_rs_structure_cached(symbol, start, end, l2_hash, l26_hash)
        
        # 3. Apply UI Contract Adapter (Transport Layer)
        # This aligns 'timestamp'->'ts' and 'structural_state'->'state' for the legacy UI
        result_ui = result.copy()
        result_ui["data"] = map_to_rs_structure_ui_contract(result["data"])
        
        return result_ui
        
    except GovernanceViolationError as e:
        raise HTTPException(status_code=403, detail=str(e))
    except ResolutionError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except ValueError as e:
        # This handles the "No data in window" edge case with descriptive UX
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"RS Structure Fetch Error [{symbol}]: {str(e)}")
        import traceback
        logger.error(traceback.format_exc())
        raise HTTPException(status_code=500, detail="Internal server error fetching RS structural alignment.")
        
@app.get("/api/v1/l6/asset/extremes/{symbol}")
async def get_extremes(
    symbol: str, 
    l28_hash: str = "", 
    _ = Depends(check_governance_active)
):
    """
    Returns All-Time High/Low and derived metrics for a symbol.
    Requires authoritative hash for EXTREMES_L2_8.
    """
    if not l28_hash:
        raise HTTPException(status_code=400, detail="Missing mandatory l28_hash.")
    
    if not state.linker:
        raise HTTPException(status_code=503, detail="System not fully initialized.")

    try:
        # 1. Registry Guard
        state.linker.validate_hash_consistency("EXTREMES_L2_8", l28_hash)
        
        # 2. Resolve & Load Artifact
        l28_path = state.linker.resolve_symbol_artifact("EXTREMES_L2_8", symbol, l28_hash)
        
        # 3. Load using DataLoader
        data = state.linker.loader.load_l2_8_artifact(l28_path)
        
        return {
            "data": data,
            "meta": {
                "symbol": symbol,
                "l28_hash": l28_hash,
                "system_hash": state.system_hash
            }
        }
        
    except GovernanceViolationError as e:
        raise HTTPException(status_code=403, detail=str(e))
    except ResolutionError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Extremes Fetch Error [{symbol}]: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error fetching symbol extremes.")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
