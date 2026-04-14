import os
import json
from datetime import datetime

class UniverseRegistryLoader:
    def __init__(self, registry_path="governance/universe_registry.json"):
        self.registry_path = registry_path
        self._load_registry()

    def _load_registry(self):
        if not os.path.exists(self.registry_path):
            raise FileNotFoundError(f"Universe registry not found at {self.registry_path}")
        with open(self.registry_path, 'r') as f:
            data = json.load(f)
            self.version = data.get("version", "unknown")
            self.last_updated = data.get("last_updated", "")
            self.symbols = data.get("symbols", {})

    def resolve_active_universe(self, timestamp: str) -> set:
        """
        Resolves the set of active symbols for a given timestamp.
        Timestamp can be ISO format or YYYY-MM-DD.
        """
        # Convert timestamp to date for comparison
        if "T" in timestamp:
            target_date = datetime.fromisoformat(timestamp.replace('Z', '+00:00')).date()
        else:
            # Assume YYYY-MM-DD
            target_date = datetime.strptime(timestamp[:10], "%Y-%m-%d").date()

        active_symbols = set()
        
        for sym, details in self.symbols.items():
            start_str = details.get("start_date")
            end_str = details.get("end_date")
            
            if not start_str:
                continue
                
            start_date = datetime.strptime(start_str, "%Y-%m-%d").date()
            
            # Check if asset was listed before or on target_date
            if start_date <= target_date:
                # Check if asset wasn't delisted before target_date
                if not end_str:
                     active_symbols.add(sym)
                else:
                    end_date = datetime.strptime(end_str, "%Y-%m-%d").date()
                    if target_date <= end_date:
                        active_symbols.add(sym)
                        
        return sorted(list(active_symbols))
