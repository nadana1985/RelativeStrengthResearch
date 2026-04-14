import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
UNIVERSE_PATH = PROJECT_ROOT / "data" / "governance" / "universe_snapshot.json"

def get_symbol_universe():
    """
    Resolves the symbol universe from universe_snapshot.json.
    """
    if not UNIVERSE_PATH.exists():
        raise FileNotFoundError(f"Universe snapshot missing: {UNIVERSE_PATH}")

    with open(UNIVERSE_PATH, "r", encoding="utf-8") as f:
        snapshot = json.load(f)

    symbols = snapshot.get("symbols", [])
    
    if not symbols:
         raise ValueError(f"Empty symbol list in {UNIVERSE_PATH}")

    # Validation: Must be USDT pairs (e.g., BTCUSDT)
    invalid_symbols = [s for s in symbols if not s.endswith("USDT")]
    if invalid_symbols:
        raise ValueError(f"Invalid symbols detected (Non-USDT): {invalid_symbols}")

    # Validation: No duplicates
    if len(symbols) != len(set(symbols)):
        raise ValueError("Duplicate symbols detected in universe_snapshot.json")

    return sorted(symbols)

if __name__ == "__main__":
    try:
        universe = get_symbol_universe()
        print(f"Loaded {len(universe)} symbols.")
        print(f"First 5: {universe[:5]}")
    except Exception as e:
        print(f"ERROR: {e}")
