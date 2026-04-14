# Detailed Implementation Specifications

## Universe Registry Schema
**Path**: `governance/universe_registry.json`

```json
{
  "version": "1.0",
  "last_updated": "2024-03-05T00:00:00Z",
  "symbols": {
    "BTCUSDT": {
      "start_date": "2017-08-01",
      "end_date": null,
      "status": "ACTIVE"
    },
    "ETHUSDT": {
      "start_date": "2017-08-01",
      "end_date": null,
      "status": "ACTIVE"
    },
    "SOLUSDT": {
      "start_date": "2020-08-11",
      "end_date": "2024-05-01",
      "status": "DELISTED"
    }
  }
}
```

## Runtime Universe Guard Pseudocode
**Path**: `src_v2/system_integrity/universe_guard.py`

```python
import json
from datetime import datetime

class UniverseGuard:
    def __init__(self, registry_path="governance/universe_registry.json"):
        with open(registry_path, 'r') as f:
            self.registry = json.load(f)["symbols"]
            
    def get_expected_universe(self, date_str: str) -> set:
        target_date = datetime.strptime(date_str, "%Y-%m-%d").date()
        expected = set()
        for sym, details in self.registry.items():
            start = datetime.strptime(details["start_date"], "%Y-%m-%d").date()
            end = datetime.strptime(details["end_date"], "%Y-%m-%d").date() if details["end_date"] else None
            
            if start <= target_date and (end is None or target_date <= end):
                expected.add(sym)
        return expected

    def validate_cross_layer_integrity(self, date_str: str, actual_sets: dict):
        \"\"\"
        actual_sets: {
            "L2": {"BTCUSDT", "ETHUSDT"},
            "L2.6": {"BTCUSDT", "ETHUSDT"},
            "L2.7": {"BTCUSDT", "ETHUSDT"}
        }
        \"\"\"
        expected_u = self.get_expected_universe(date_str)
        
        for layer, current_u in actual_sets.items():
            if current_u != expected_u:
                missing = expected_u - current_u
                extra = current_u - expected_u
                raise ValueError(f"Universe Collapse in {layer} for {date_str}. Missing: {missing}, Extra: {extra}")
        
        # Check cross-layer equivalence
        u_l2 = actual_sets.get("L2", set())
        u_l26 = actual_sets.get("L2.6", set())
        u_l27 = actual_sets.get("L2.7", set())
        
        if not (u_l2 == u_l26 == u_l27):
            raise ValueError(f"Cross-layer invariant U2 == U26 == U27 violated. L2:{len(u_l2)} L2.6:{len(u_l26)} L2.7:{len(u_l27)}")
        
        return True
```

## Replay Validation Governance Workflow

Replay testing enforces reproducibility by comparing current outputs against governed frozen baselines.

**Workflow Steps:**
1. **Load Frozen State**: Load `SIAP` snapshot indicating baseline commit and expected environment hashes.
2. **Resolve Expected Universe**: Query `universe_registry.json` for the given test window timestamp to compute `Expected_U`.
3. **Assert Input Integrity**: Ensure baseline artifact metadata is fully populated and `.meta.json` sidecars exist for all inputs.
4. **Trigger Pipeline Replay**: Execute execution wrapper for the test window, restricting inputs strictly to the window parameters.
5. **Detect Universe Collapse**: Assert the output dimensions naturally resolve exactly to `Expected_U`. Fail immediately if missing. 
6. **Compare Deterministic Outputs**: Compute SHA256 of the new replay artifacts. 
7. **Evaluate Match**: If replay hashes differ from production / baseline hashes, fail the CI test and report precise deterministic drift.
