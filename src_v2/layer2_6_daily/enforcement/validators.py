import numpy as np

from ..core.transition_matrix import (
    ConstitutionalViolation,
    MATRIX_HASH,
    STATE_ENUM,
    TransitionMatrix
)

def validate_transition_matrix_hash(expected_hash: str):
    if expected_hash != MATRIX_HASH:
        raise ConstitutionalViolation(
            f"Transition Matrix hash mismatch. Expected {expected_hash}, got {MATRIX_HASH}."
        )

def validate_index_monotonicity(dates: np.ndarray, indices: np.ndarray):
    if len(indices) <= 1:
        return
        
    diffs = np.diff(indices)
    if not np.all(diffs == 1):
        raise ConstitutionalViolation("Indices are not a strict monotonic +1 integer sequence.")
        
    # Ensure dates are strictly monotonically increasing
    date_diffs = np.diff(dates)
    if not np.all(date_diffs > 0):
        # We also need to handle equal dates maybe? No, "Verified no duplicate dates" per invariant
        raise ConstitutionalViolation("Dates are not strictly monotonically increasing.")

def validate_no_null_structural_state(states: np.ndarray):
    for i, s in enumerate(states):
        if s is None or str(s) == 'nan' or str(s) == 'None':
            raise ConstitutionalViolation(f"Null or missing structural state found at index {i}.")
        if s not in STATE_ENUM:
            raise ConstitutionalViolation(f"Invalid structural state '{s}' discovered at index {i}.")

def validate_prefix_freeze_stability(baseline_states: np.ndarray, new_states: np.ndarray, freeze_index: int):
    # Truncate to the length of the shortest array if needed
    safe_len = min(len(baseline_states), len(new_states))
    check_len = min(freeze_index + 1, safe_len)
    
    if check_len == 0:
        return
        
    if not np.array_equal(baseline_states[:check_len], new_states[:check_len]):
        raise ConstitutionalViolation(f"Prefix freeze stability violated prior to or at freeze_index {freeze_index}.")

def validate_no_backward_mutation(baseline_states: np.ndarray, perturbed_states: np.ndarray, mutation_index: int):
    if mutation_index <= 0:
        return
        
    safe_len = min(len(baseline_states), len(perturbed_states))
    check_len = min(mutation_index, safe_len)
    
    if not np.array_equal(baseline_states[:check_len], perturbed_states[:check_len]):
        raise ConstitutionalViolation(f"Backward mutation detected prior to perturbation at index {mutation_index}.")

def validate_sensitivity_catastrophic_drift(
    baseline_events: np.ndarray,
    baseline_states: np.ndarray,
    perturbed_states: np.ndarray,
    perturbation_index: int
):
    # 1. Prefix Regime Erasure is checked by validate_no_backward_mutation
    validate_no_backward_mutation(baseline_states, perturbed_states, perturbation_index)
    
    n = len(baseline_states)
    if perturbation_index >= n - 1:
        return
        
    # Calculate Flip Ratio
    f_count = np.sum(baseline_states[perturbation_index+1:] != perturbed_states[perturbation_index+1:])
    f_ratio = f_count / (n - 1 - perturbation_index)
    
    # Condition 1: Non-Pivot Global Cascade Validation
    base_event = baseline_events[perturbation_index]
    base_state = baseline_states[perturbation_index]
    
    is_non_pivot = False
    if base_event == "RANGE_BEHAVIOR":
        is_non_pivot = True
    elif base_event in ["HIGHER_LOW_CONFIRMED", "LOWER_HIGH_CONFIRMED"] and base_state in ["ACCUMULATION", "DISTRIBUTION"]:
        is_non_pivot = True
        
    if is_non_pivot and f_ratio >= 0.95:
        raise ConstitutionalViolation(
            f"Catastrophic Drift: F_ratio {f_ratio:.3f} >= 0.95 triggered from non-pivot event '{base_event}' "
            f"at index {perturbation_index}."
        )
        
    # Condition 2: Phantom Phase Inversion
    # We must ensure every transition in perturbed_states is mathematically possible 
    # according to the TransitionMatrix, indicating no illegal jump or matrix corruption.
    for i in range(perturbation_index, len(perturbed_states) - 1):
        s1 = perturbed_states[i]
        s2 = perturbed_states[i+1]
        
        valid_targets = set(TransitionMatrix[s1].values())
        if s2 not in valid_targets:
            raise ConstitutionalViolation(
                f"Catastrophic Drift: Phantom Phase Inversion. Invalid transition jump from {s1} to {s2} at index {i}."
            )
