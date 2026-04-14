from datetime import datetime
import pandas as pd
from typing import List, Dict, Any

VALID_STATES = {"HH", "HL", "LH", "LL", "UNDEFINED"}

def map_to_rs_structure_ui_contract(raw_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Hardened UI Contract Adapter.
    Separates Backend Layer 2.6/5 semantics from Frontend UI expectations.
    Maps:
      - timestamp (ms/dt) -> ts (ISO 8601 UTC)
      - structural_state -> state
    """
    transformed = []
    for row in raw_data:
        # 1. State Normalization & Domain Validation
        state = row.get("structural_state", "UNDEFINED")
        if state is None:
            state = "UNDEFINED"
        
        if state not in VALID_STATES:
            # Fallback to UNDEFINED rather than crashing if we encounter unknown future states,
            # but log/assert in development to identify bugs.
            raise ValueError(f"Governance Protocol Violation: Invalid structural state '{state}' detected at boundary.")
        
        # 2. Timestamp Normalization (Strict ISO 8601 UTC)
        ts_raw = row.get("timestamp")
        if ts_raw is None:
            raise ValueError("Contract Violation: Missing timestamp in Read Model record.")

        if isinstance(ts_raw, (int, float)):
             # Convert ms epoch to UTC datetime
             dt = datetime.fromtimestamp(ts_raw / 1000.0)
        else:
             # Handle string or Timestamp objects
             dt = pd.to_datetime(ts_raw)
        
        # Consistent ISO format: YYYY-MM-DDTHH:MM:SSZ
        ts_iso = dt.strftime('%Y-%m-%dT%H:%M:%SZ')
        
        # 3. Payload Construction
        # We explicitly map only the fields required for the UI contract
        mapped = {
            "ts": ts_iso,
            "state": state,
            "rs": row.get("rs"),
            "open_rs": row.get("open_rs"),
            "high_rs": row.get("high_rs"),
            "low_rs": row.get("low_rs"),
            "close_rs": row.get("close_rs"),
            "event": row.get("event", ""),
            "delta_t": row.get("delta_t"),
            "regime_phase": row.get("regime_phase")
        }
        
        # 4. Mandatory Field Verification
        MANDATORY = {"ts", "state", "rs"}
        for key in MANDATORY:
            if mapped[key] is None:
                 raise ValueError(f"Contract Violation: Mandatory field '{key}' is null at boundary.")
            
        transformed.append(mapped)
        
    return transformed
