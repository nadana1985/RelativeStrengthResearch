import sys
import os
import json

# Add absolute path to src_v2 for imports
# Assuming f:\RelativeStrengthResearch is the root
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))

from src_v2.layer6.extractors.hh_transition_extractor import extract_hh_transitions

def test_hh_extractor():
    # Mock L2.6 Artifact
    # Indices:    0    1    2    3    4    5    6    7    8    9
    mock_artifact = {
        "symbol": "MOCK",
        "timestamps": [100, 200, 300, 400, 500, 600, 700, 800, 900, 1000],
        "structural_states": ["LL", "LL", "HH", "HH", "HH", "HH", "HL", "HL", "HH", "HH"],
        "events": [
            "UNDEFINED",
            "UNDEFINED",
            "HIGHER_HIGH_CONFIRMED", # i=2
            "RANGE_BEHAVIOR",
            "RANGE_BEHAVIOR",
            "RANGE_BEHAVIOR",
            "LOWER_HIGH_CONFIRMED", # State changes at i=6 to HL
            "RANGE_BEHAVIOR",
            "HIGHER_HIGH_CONFIRMED", # i=8
            "RANGE_BEHAVIOR"         # Ongoing HH until end (i=9)
        ],
        "open":  [1.0]*10,
        "high":  [1.0, 1.2, 1.5, 1.4, 1.3, 1.2, 1.1, 1.0, 1.6, 1.5],
        "low":   [0.8, 0.9, 1.0, 1.1, 1.0, 0.9, 0.8, 0.7, 1.2, 1.1],
        "close": [0.9, 1.0, 1.4, 1.3, 1.2, 1.1, 0.9, 0.8, 1.5, 1.4],
        "sidecar": {}
    }
    
    result = extract_hh_transitions(mock_artifact)
    
    print("Extracted Events JSON:")
    print(json.dumps(result, indent=2))
    
    # Assertions
    assert len(result["events"]) == 2, f"Expected 2 events, got {len(result['events'])}"
    
    # Event 1: Completed HH
    ev1 = result["events"][0]
    expected_conf_idx = 2
    assert ev1["event_id"] == "MOCK_300_HH"
    expected_trans_idx = 6
    
    assert ev1["hh"]["confirmation"]["index"] == expected_conf_idx
    assert "peak" not in ev1["hh"], "Peak should not be in the output"
    assert ev1["transition"]["status"] == "COMPLETED"
    assert ev1["transition"]["termination_reason"] == "STATE_CHANGE"
    assert ev1["transition"]["to_state"] == "HL"
    assert ev1["transition"]["bars_between"] == (expected_trans_idx - expected_conf_idx)
    assert ev1["structure_context"]["regime_duration_bars"] == (expected_trans_idx - expected_conf_idx)
    
    # Event 2: Ongoing HH
    ev2 = result["events"][1]
    expected_conf_idx_2 = 8
    last_idx = 9
    
    assert ev2["hh"]["confirmation"]["index"] == expected_conf_idx_2
    assert ev2["transition"]["status"] == "ONGOING"
    assert ev2["transition"]["termination_reason"] == "END_OF_DATA"
    assert ev2["transition"]["bars_since_hh"] == (last_idx - expected_conf_idx_2)
    assert ev2["next_state"] is None
    
    print("\n✅ Verification SUCCESS: All logic grounded and validated.")

if __name__ == "__main__":
    test_hh_extractor()
