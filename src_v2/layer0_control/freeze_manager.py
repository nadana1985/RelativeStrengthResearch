import json
import datetime
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
FREEZE_CONFIG_PATH = PROJECT_ROOT / "data" / "governance" / "DATA_WINDOW_v2.0.json"
REGISTRY_PATH = PROJECT_ROOT / "governance" / "governance_registry.json"

def get_authoritative_freeze(strict_mode=True, debug_mode=False):
    """
    Extracts and validates the freeze timestamp from DATA_WINDOW_v2.0.json.
    Normalizes freeze authority: freeze_timestamp_ms is the single source of truth.
    """
    if not FREEZE_CONFIG_PATH.exists():
        raise FileNotFoundError(f"Freeze configuration missing: {FREEZE_CONFIG_PATH}")

    with open(FREEZE_CONFIG_PATH, "r", encoding="utf-8") as f:
        config = json.load(f)

    freeze_ms = config.get("freeze_timestamp_ms")
    if freeze_ms is None:
        raise ValueError("Invalid freeze configuration: missing 'freeze_timestamp_ms'")

    # 1. Grid-Alignment Guard: Must be 00:00 UTC (Multiple of 1 day in ms)
    DAY_MS = 24 * 60 * 60 * 1000
    if freeze_ms % DAY_MS != 0:
        raise ValueError(f"Temporal Alignment Error: Freeze timestamp ({freeze_ms}) is not aligned to the 00:00 UTC grid.")

    # 2. Derive UTC Date String (Deterministic)
    # Using explicit utcfromtimestamp and timezone-aware replacement
    dt_utc = datetime.datetime.utcfromtimestamp(freeze_ms / 1000).replace(tzinfo=datetime.timezone.utc)
    freeze_date_utc = dt_utc.strftime("%Y-%m-%dT%H:%M:%SZ")

    # 3. Registry-based monotonicity check (if in strict mode)
    if strict_mode and not debug_mode and REGISTRY_PATH.exists():
        with open(REGISTRY_PATH, "r", encoding="utf-8") as f:
            registry = json.load(f)
            last_freeze = registry.get("freeze_authority_registry", {}).get("freeze_timestamp_ms", 0)
            
            if freeze_ms < last_freeze:
                raise ValueError(f"Monotonicity Violation: New freeze ({freeze_ms}) is earlier than Registry freeze ({last_freeze}). Use debug_mode=True to override.")

    return {
        "freeze_timestamp_ms": freeze_ms,
        "freeze_date_utc": freeze_date_utc,
        "mode": "DEBUG" if debug_mode else "STRICT"
    }

if __name__ == "__main__":
    try:
        freeze = get_authoritative_freeze()
        print(json.dumps(freeze, indent=2))
    except Exception as e:
        print(f"ERROR: {e}")
