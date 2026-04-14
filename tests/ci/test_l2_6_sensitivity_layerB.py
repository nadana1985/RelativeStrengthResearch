import pytest
import numpy as np
from src_v2.layer2_6.core.state_machine import compute_structural_state
from src_v2.layer2_6.enforcement.validators import validate_sensitivity_catastrophic_drift, ConstitutionalViolation

def test_l2_6_sensitivity_layerB_catastrophic_drift():
    # Construct a synthetic but purely constitutional baseline environment
    # 6 bars minimum to pass swing windows.
    baseline_events = np.array([
        "NOTHING", "NOTHING", "STRUCTURAL_BEAR_BREAK", "NOTHING", "LOWER_HIGH_CONFIRMED", "NOTHING"
    ])
    baseline_states = compute_structural_state(baseline_events)
    
    # Baseline expected:
    # 0: ACCUMULATION (initial)
    # 1: ACCUMULATION
    # 2: ACCELERATION_BEAR (break)
    # 3: ACCELERATION_BEAR
    # 4: ACCELERATION_BEAR (LH confirmed)
    # 5: ACCELERATION_BEAR
    
    # ---------------------------------------------------------
    # Scenario 1: Legal amplification cascade (allowed)
    # Perturbation converts the final NOTHING into a LOWER_LOW_CONFIRMED (also mapped to ACCELERATION_BEAR)
    perturbation_index_1 = 5
    perturbed_events_1 = baseline_events.copy()
    perturbed_events_1[perturbation_index_1] = "LOWER_LOW_CONFIRMED"
    perturbed_states_1 = compute_structural_state(perturbed_events_1)
    
    try:
        validate_sensitivity_catastrophic_drift(
            baseline_events, baseline_states, perturbed_states_1, perturbation_index_1
        )
    except ConstitutionalViolation:
        pytest.fail("Legal sensitivity amplification triggered a catastrophic halt incorrectly.")
        
    # ---------------------------------------------------------
    # Scenario 2: Phantom phase inversion (Tier 1 Halt)
    # Tick perturbation forces the system into ACCELERATION_BULL without a structural break or higher high
    perturbation_index_2 = 5
    perturbed_states_inversion = baseline_states.copy()
    perturbed_states_inversion[perturbation_index_2] = "ACCELERATION_BULL"
    
    with pytest.raises(ConstitutionalViolation, match="Catastrophic Drift: Phantom phase inversion detected"):
        validate_sensitivity_catastrophic_drift(
            baseline_events, baseline_states, perturbed_states_inversion, perturbation_index_2
        )
        
    # ---------------------------------------------------------
    # Scenario 3: Backward mutation (Tier 1 Halt)
    # A ripple changes state *before* the perturbation index
    perturbation_index_3 = 4 # Modifying index 4
    perturbed_states_backward = baseline_states.copy()
    perturbed_states_backward[3] = "DECELERATION_BEAR" # Mutating index 3!
    
    with pytest.raises(ConstitutionalViolation, match="Catastrophic Drift: Backward mutation detected"):
        validate_sensitivity_catastrophic_drift(
            baseline_events, baseline_states, perturbed_states_backward, perturbation_index_3
        )
