import numpy as np

from .transition_matrix import TransitionMatrix, INITIAL_STATE, ConstitutionalViolation

def compute_structural_state(events: np.ndarray):
    n = len(events)
    states = np.empty(n, dtype=object)
    
    if n == 0:
        return states
        
    states[0] = INITIAL_STATE
    
    for i in range(1, n):
        prev_state = states[i-1]
        event = events[i]
        
        if event == "UNDEFINED":
            states[i] = prev_state
            continue

        if prev_state not in TransitionMatrix:
            raise ConstitutionalViolation(f"Illegal previous state: {prev_state}")
            
        if event not in TransitionMatrix[prev_state]:
            raise ConstitutionalViolation(f"Illegal event {event} for state {prev_state}")
            
        states[i] = TransitionMatrix[prev_state][event]
        
    return states
