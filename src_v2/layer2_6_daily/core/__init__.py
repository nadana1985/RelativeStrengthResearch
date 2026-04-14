import numpy as np

from .transition_matrix import (
    TransitionMatrix,
    MATRIX_HASH,
    STATE_ENUM,
    EVENT_ENUM,
    INITIAL_STATE,
    SWING_WINDOW_N,
    ConstitutionalViolation
)

from .swing_detection import detect_swings
from .event_classifier import classify_events
from .state_machine import compute_structural_state
from .domain_contract import validate_ohlc_contract

def run_layer2_6_pipeline(open_arr: np.ndarray, high_arr: np.ndarray, low_arr: np.ndarray, close_arr: np.ndarray):
    """
    Absolute beginning of pipeline entry.
    Enforces strict perimeter domain contracts before any computation.

    CONTRACT:
    - Input arrays MUST represent Relative Strength (RS) levels (R_t).
    - Input must NOT represent price or returns.
    - All computations assume a dimensionless ratio domain.
    - NaN values MAY exist and must be preserved; logic will skip invalid windows.
    """
    validate_ohlc_contract(open_arr, high_arr, low_arr, close_arr)
    
    swing_highs, swing_lows = detect_swings(high_arr, low_arr)
    events = classify_events(high_arr, low_arr, close_arr, swing_highs, swing_lows)
    states = compute_structural_state(events)
    
    return states, events, swing_highs, swing_lows

__all__ = [
    "TransitionMatrix",
    "MATRIX_HASH",
    "STATE_ENUM",
    "EVENT_ENUM",
    "INITIAL_STATE",
    "SWING_WINDOW_N",
    "ConstitutionalViolation",
    "detect_swings",
    "classify_events",
    "compute_structural_state",
    "validate_ohlc_contract",
    "run_layer2_6_pipeline",
]
