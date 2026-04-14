import json
import hashlib
from pathlib import Path
from .universe_manager import get_symbol_universe

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
REGISTRY_PATH = PROJECT_ROOT / "governance" / "governance_registry.json"

def compute_sha256(filepath: Path) -> str:
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()

def resolve_l1_inputs():
    """
    Explicitly resolves inputs for Layer 1 based on the Universe.
    Identifies {symbol}_raw.json files in staging.
    """
    symbols = get_symbol_universe()
    staging_dir = PROJECT_ROOT / "data" / "raw_staging"
    
    manifest = []
    missing = []
    
    for symbol in symbols:
        expected_path = staging_dir / f"{symbol}_raw.json"
        if expected_path.exists():
            manifest.append(str(expected_path))
        else:
            missing.append(symbol)
            
    return sorted(manifest), missing

def resolve_registry_artifacts(stage_key):
    """
    Resolves artifacts for a governed stage using the Registry as the source of truth.
    Recursively verifies individual files if a directory is specified.
    """
    if not REGISTRY_PATH.exists():
        raise FileNotFoundError("Governance registry missing.")
        
    with open(REGISTRY_PATH, "r", encoding="utf-8") as f:
        registry = json.load(f)
        
    stage_info = registry.get("stage_registry", {}).get(stage_key)
    if not stage_info:
        return []

    artifact_dir = PROJECT_ROOT / stage_info["artifact_path"]
    if not artifact_dir.exists():
         return []

    # Logic: Registry knows WHAT is governed. 
    # For L1 (RAW_L1), we look for all .json files in its production dir.
    # Verification: Each file must have a .meta.json confirming it belongs to this registry state.
    
    # NOTE: Since registry is collective, we use the Universe to know which symbols to verify.
    symbols = get_symbol_universe()
    manifest = []
    
    for symbol in symbols:
        # Search for symbol artifact: {symbol}__*.json
        matches = list(artifact_dir.glob(f"{symbol}__*.json"))
        # Exclude .meta.json from the main list
        matches = [m for m in matches if not m.name.endswith(".meta.json")]
        
        if len(matches) > 1:
            # We must resolve which one is governed. The one whose hash was used for RAW_L1?
            # Or the registry should have specified it.
            # Recommendation: L0-Control expects EXACTLY ONE governed artifact per symbol in production.
            pass
        
        if matches:
            # In Phase A, we just list them. Verification logic would assert hash matches meta.
            manifest.append(str(matches[0]))

    return sorted(manifest)

if __name__ == "__main__":
    try:
        l1_files, missing = resolve_l1_inputs()
        print(f"L1 Inputs: {len(l1_files)} found, {len(missing)} missing.")
        if missing:
            print(f"  Missing: {missing[:5]}...")
    except Exception as e:
        print(f"ERROR: {e}")
