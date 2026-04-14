import json
import hashlib

class ConstitutionalViolation(Exception):
    pass

STATE_ENUM = {
    "HIGHER_HIGH",
    "HIGHER_LOW",
    "LOWER_HIGH",
    "LOWER_LOW",
}

EVENT_ENUM = {
    "HIGHER_HIGH_CONFIRMED",
    "LOWER_HIGH_CONFIRMED",
    "HIGHER_LOW_CONFIRMED",
    "LOWER_LOW_CONFIRMED",
    "STRUCTURE_BREAK_UP",
    "STRUCTURE_BREAK_DOWN",
    "RANGE_BEHAVIOR",
    "UNDEFINED",
}

INITIAL_STATE = "LOWER_LOW"
SWING_WINDOW_N = 2

# TOTAL FUNCTION: (State x Event) -> Next State
TransitionMatrix = {
    "HIGHER_HIGH": {
        "HIGHER_HIGH_CONFIRMED": "HIGHER_HIGH",
        "LOWER_HIGH_CONFIRMED": "LOWER_HIGH",
        "HIGHER_LOW_CONFIRMED": "HIGHER_LOW",
        "LOWER_LOW_CONFIRMED": "LOWER_LOW",
        "STRUCTURE_BREAK_UP": "HIGHER_HIGH",
        "STRUCTURE_BREAK_DOWN": "LOWER_LOW",
        "RANGE_BEHAVIOR": "HIGHER_HIGH",
        "UNDEFINED": "HIGHER_HIGH"
    },
    "HIGHER_LOW": {
        "HIGHER_HIGH_CONFIRMED": "HIGHER_HIGH",
        "LOWER_HIGH_CONFIRMED": "LOWER_HIGH",
        "HIGHER_LOW_CONFIRMED": "HIGHER_LOW",
        "LOWER_LOW_CONFIRMED": "LOWER_LOW",
        "STRUCTURE_BREAK_UP": "HIGHER_HIGH",
        "STRUCTURE_BREAK_DOWN": "LOWER_LOW",
        "RANGE_BEHAVIOR": "HIGHER_LOW",
        "UNDEFINED": "HIGHER_LOW"
    },
    "LOWER_HIGH": {
        "HIGHER_HIGH_CONFIRMED": "HIGHER_HIGH",
        "LOWER_HIGH_CONFIRMED": "LOWER_HIGH",
        "HIGHER_LOW_CONFIRMED": "HIGHER_LOW",
        "LOWER_LOW_CONFIRMED": "LOWER_LOW",
        "STRUCTURE_BREAK_UP": "HIGHER_HIGH",
        "STRUCTURE_BREAK_DOWN": "LOWER_LOW",
        "RANGE_BEHAVIOR": "LOWER_HIGH",
        "UNDEFINED": "LOWER_HIGH"
    },
    "LOWER_LOW": {
        "HIGHER_HIGH_CONFIRMED": "HIGHER_HIGH",
        "LOWER_HIGH_CONFIRMED": "LOWER_HIGH",
        "HIGHER_LOW_CONFIRMED": "HIGHER_LOW",
        "LOWER_LOW_CONFIRMED": "LOWER_LOW",
        "STRUCTURE_BREAK_UP": "HIGHER_HIGH",
        "STRUCTURE_BREAK_DOWN": "LOWER_LOW",
        "RANGE_BEHAVIOR": "LOWER_LOW",
        "UNDEFINED": "LOWER_LOW"
    }
}

def _validate_totality():
    for state in STATE_ENUM:
        if state not in TransitionMatrix:
            raise ConstitutionalViolation(f"Missing state in TransitionMatrix: {state}")
        transitions = TransitionMatrix[state]
        for event in EVENT_ENUM:
            if event not in transitions:
                raise ConstitutionalViolation(f"Missing event {event} for state {state}")
            next_state = transitions[event]
            if next_state not in STATE_ENUM:
                raise ConstitutionalViolation(f"Invalid next state {next_state}")

        for mapped_event in transitions:
            if mapped_event not in EVENT_ENUM:
                raise ConstitutionalViolation(f"Unexpected mapped event {mapped_event} for state {state}")
                
    if len(STATE_ENUM) != len(TransitionMatrix):
        raise ConstitutionalViolation(f"TransitionMatrix has {len(TransitionMatrix)} states, expected {len(STATE_ENUM)}")

_validate_totality()

def _compute_matrix_hash():
    serialized = json.dumps(TransitionMatrix, sort_keys=True, separators=(',', ':'))
    return hashlib.sha256(serialized.encode('utf-8')).hexdigest()

MATRIX_HASH = _compute_matrix_hash()
