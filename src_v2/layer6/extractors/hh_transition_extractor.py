"""
HH TRANSITION EXTRACTOR (L6 READ MODEL)
Grounded in L2.6 Data Contract and State Machine Logic.
"""

from typing import List, Dict, Optional

def extract_hh_transitions(l2_6_artifact: Dict) -> Dict:
    """
    Extracts Higher High (HH) events and their subsequent structural state transitions.
    
    RULES:
    1. PRIMARY ANCHOR: Confirmation Bar (where event == 'HIGHER_HIGH_CONFIRMED')
    2. VISUAL CONTEXT: Peak Bar (offset by -2 bars)
    3. TRANSITION: First index where structural_state changes from 'HH'.
    4. ONGOING: If no transition occurs before the series ends, status is 'ONGOING'.
    5. MOVE %: Calculated Close-to-Close from Confirmation to Transition (or current).
    """
    symbol = l2_6_artifact.get("symbol", "UNKNOWN")
    timestamps = l2_6_artifact.get("timestamps", [])
    states = l2_6_artifact.get("structural_states", [])
    events = l2_6_artifact.get("events", [])
    opens = l2_6_artifact.get("open", [])
    highs = l2_6_artifact.get("high", [])
    lows = l2_6_artifact.get("low", [])
    closes = l2_6_artifact.get("close", [])
    
    n_bars = len(timestamps)
    sw_window = 2 # SWING_WINDOW_N from transition_matrix
    
    results = []

    for i in range(n_bars):
        # Only process HH events
        if events[i] == "HIGHER_HIGH_CONFIRMED":
            
            hh_entry = {
                "event_id": f"{symbol}_{timestamps[i]}_HH",
                "hh": {
                    "confirmation": {
                        "index": i,
                        "timestamp": timestamps[i],
                        "open": opens[i],
                        "high": highs[i],
                        "low": lows[i],
                        "close": closes[i]
                    }
                }
            }
            
            # Step 2: Search for Next State Transition
            next_state_data = None
            found_transition = False
            
            for j in range(i + 1, n_bars):
                if states[j] != states[i]:
                    # Transition detected
                    next_state_data = {
                        "state": states[j],
                        "index": j,
                        "timestamp": timestamps[j],
                        "close": closes[j]
                    }
                    
                    hh_entry["transition"] = {
                        "status": "COMPLETED",
                        "termination_reason": "NEXT_STATE",
                        "start_timestamp": timestamps[i],
                        "end_timestamp": timestamps[j],
                        "duration_days": j - i,
                        "percent_move": ((closes[j] - closes[i]) / closes[i] * 100) if closes[i] != 0 else 0,
                        "from_state": states[i],
                        "to_state": states[j]
                    }
                    
                    hh_entry["structure_context"] = {
                        "hh_state_at_event": states[i],
                        "next_state_detected": states[j],
                        "regime_duration_bars": j - i
                    }
                    found_transition = True
                    break
            
            # Step 3: Handle Ongoing State (Terminal bar reach)
            if not found_transition:
                last_idx = n_bars - 1
                hh_entry["next_state"] = None
                hh_entry["transition"] = {
                    "status": "ONGOING",
                    "termination_reason": "LAST_DATA",
                    "start_timestamp": timestamps[i],
                    "end_timestamp": timestamps[last_idx],
                    "duration_days": last_idx - i,
                    "percent_move": ((closes[last_idx] - closes[i]) / closes[i] * 100) if closes[i] != 0 else 0,
                    "from_state": states[i],
                    "to_state": None
                }
                hh_entry["structure_context"] = {
                    "hh_state_at_event": states[i],
                    "next_state_detected": None,
                    "regime_duration_bars": last_idx - i
                }
            else:
                hh_entry["next_state"] = next_state_data

            results.append(hh_entry)
            
    return {
        "symbol": symbol,
        "events": results
    }
