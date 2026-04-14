import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
REGISTRY_PATH = PROJECT_ROOT / "governance" / "governance_registry.json"

def get_ingestion_config(full_history=True):
    """
    Calculates ingestion parameters based on the Governed Registry.
    Currently locked to full-history mode (start_ts=0).
    """
    if not REGISTRY_PATH.exists():
        return {"start_ts": 0, "retries": 5}

    with open(REGISTRY_PATH, "r", encoding="utf-8") as f:
        registry = json.load(f)

    # Lineage derivation logic (Planted but not yet activated for incremental)
    # L1 Stage check
    l1_info = registry.get("stage_registry", {}).get("LAYER1", {})
    last_updated = l1_info.get("last_updated_utc")

    # Success Definition Rule: In Full History mode, start_ts is ALWAYS 0.
    if full_history:
        start_ts = 0
    else:
        # Placeholder for future incremental logic (derived from lineage)
        # start_ts = registry.get("last_checkpoint_ts", 0) 
        start_ts = 0

    return {
        "start_ts": start_ts,
        "retries": 5,
        "timeout_seconds": 10,
        "lineage_checkpoint": last_updated
    }

if __name__ == "__main__":
    try:
        config = get_ingestion_config()
        print(f"Ingestion Config: {json.dumps(config, indent=2)}")
    except Exception as e:
        print(f"ERROR: {e}")
