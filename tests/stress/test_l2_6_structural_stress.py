import pytest
import numpy as np

from src_v2.layer2_6.core.swing_detection import detect_swings
from src_v2.layer2_6.core.event_classifier import classify_events
from src_v2.layer2_6.core.state_machine import compute_structural_state

# ==============================================================================
# 1. test_strict_uptrend
# ==============================================================================
def test_strict_uptrend():
    """
    Construct:
    - Monotonically increasing weekly closes.
    - High > previous swing high (higher highs).
    - No lower swing lows (no pullbacks triggering bear states).
    """
    n = 20
    closes = np.arange(10, 10 + n, dtype=float)
    highs = closes + 1.0
    lows = closes - 1.0
    
    # We must explicitly construct swings to trigger events instead of RANGE_BEHAVIOR.
    # Swing window is 2. We place swing highs at index 3, 8, 13.
    # Each swing high naturally exceeds the prior because base arrays increase monotonically.
    for i in [3, 8, 13]:
        highs[i] += 2.0
        
    # We place swing lows at index 5, 10, 15. The base array ensures higher lows.
    for i in [5, 10, 15]:
        lows[i] -= 2.0
        
    swing_highs, swing_lows = detect_swings(highs, lows)
    events = classify_events(highs, lows, closes, swing_highs, swing_lows)
    states = compute_structural_state(events)
    
    assert "ACCELERATION_BULL" in states, "System failed to enter ACCELERATION_BULL despite higher highs."
    assert "DECELERATION_BULL" not in states, "False deceleration triggered in strict uptrend."
    assert "DISTRIBUTION" not in states, "Bear state appeared in strict uptrend."
    assert "ACCELERATION_BEAR" not in states, "Bear state appeared in strict uptrend."

# ==============================================================================
# 2. test_flatline_market
# ==============================================================================
def test_flatline_market():
    """
    Construct: All OHLC identical. No volatility.
    """
    n = 20
    closes = np.full(n, 100.0)
    highs = np.full(n, 100.0)
    lows = np.full(n, 100.0)
    
    swing_highs, swing_lows = detect_swings(highs, lows)
    events = classify_events(highs, lows, closes, swing_highs, swing_lows)
    states = compute_structural_state(events)
    
    # Argmax on identical values returns the first index, so max_val condition fails for i == SWING_WINDOW_N.
    # Therefore, no swings flag.
    assert all(e == "RANGE_BEHAVIOR" for e in events), "False event generated in zero volatility."
    assert all(s == "ACCUMULATION" for s in states), "Failed to remain in ACCUMULATION under zero volatility."
    assert "ACCELERATION_BULL" not in states
    assert "ACCELERATION_BEAR" not in states

# ==============================================================================
# 3. test_micro_oscillation_without_break
# ==============================================================================
def test_micro_oscillation_without_break():
    """
    Construct: Alternating small up/down bars.
    No higher high beyond initial. No lower low beyond initial.
    """
    n = 25
    closes = np.full(n, 100.0)
    highs = np.full(n, 105.0)
    lows = np.full(n, 95.0)
    
    # Oscillate faster than the swing window (every bar) to simulate micro noise
    # This prevents any consecutive N-bar peaks, resulting in 0 swings.
    for i in range(n):
        if i % 2 == 0:
            highs[i] = 104.0
            lows[i] = 96.0
        else:
            highs[i] = 105.0
            lows[i] = 95.0
            
    swing_highs, swing_lows = detect_swings(highs, lows)
    events = classify_events(highs, lows, closes, swing_highs, swing_lows)
    states = compute_structural_state(events)
    
    assert "ACCELERATION_BULL" not in states
    assert "ACCELERATION_BEAR" not in states
    # It must remain in ACCUMULATION because no formal swings escape the micro noise filter.
    assert all(s == "ACCUMULATION" for s in states), "Structural flip occurred without strict bound break."

# ==============================================================================
# 4. test_single_massive_breakdown
# ==============================================================================
def test_single_massive_breakdown():
    """
    Construct: Long accumulation, single large break down.
    """
    n = 20
    closes = np.full(n, 100.0)
    highs = np.full(n, 105.0)
    lows = np.full(n, 95.0)
    
    # Massive breakdown at index 15
    closes[15:] = 50.0
    highs[15:] = 60.0
    lows[15] = 30.0  # Spike low to trigger swing
    lows[16:] = 45.0 # Recover slightly to confirm low at 15
    
    swing_highs, swing_lows = detect_swings(highs, lows)
    events = classify_events(highs, lows, closes, swing_highs, swing_lows)
    states = compute_structural_state(events)
    
    # Expectation: Immediate ACCELERATION_BEAR. No skipping to ACCELERATION_BULL.
    assert "ACCELERATION_BEAR" in states
    assert "ACCELERATION_BULL" not in states, "Illegally bypassed to bull state."
    
    # Find the transition path
    bear_idx = np.where(states == "ACCELERATION_BEAR")[0][0]
    # In a clean drop from null state, we transition ACCUMULATION -> LOWER_LOW_CONFIRMED -> ACCELERATION_BEAR.
    assert states[bear_idx - 1] == "ACCUMULATION", "Transition path violated matrix topology."

# ==============================================================================
# 5. test_buffer_resolution_from_deceleration
# ==============================================================================
def test_buffer_resolution_from_deceleration():
    """
    Construct:
    - Clear ACCELERATION_BULL.
    - Then lower high.
    - Then lower low.
    """
    n = 30
    closes = np.full(n, 100.0)
    highs = np.full(n, 105.0)
    lows = np.full(n, 95.0)
    
    # 1. Establish ACCELERATION_BULL via Higher High (Initial high at 5, HH at 10)
    highs[5] = 110.0
    highs[10] = 120.0
    
    # 2. Trigger DECELERATION_BULL via Lower High at 15
    highs[15] = 115.0
    
    # 3. Trigger DISTRIBUTION via Lower Low at 25 (requires a prior low to go lower from)
    lows[8] = 90.0  # Establish a low between the highs
    lows[20] = 80.0 # Lower low at 20
    
    swing_highs, swing_lows = detect_swings(highs, lows)
    events = classify_events(highs, lows, closes, swing_highs, swing_lows)
    states = compute_structural_state(events)
    
    # Assert sequence follows the specific buffer path:
    assert "ACCELERATION_BULL" in states
    assert "DECELERATION_BULL" in states
    assert "DISTRIBUTION" in states
    
    accel_bull_idx = np.where(states == "ACCELERATION_BULL")[0][0]
    decel_bull_idx = np.where(states == "DECELERATION_BULL")[0][0]
    dist_idx = np.where(states == "DISTRIBUTION")[0][0]
    
    assert decel_bull_idx > accel_bull_idx, "Must flow from Bull to Decel."
    assert dist_idx > decel_bull_idx, "Must flow from Decel to Dist."
    
    # Ensure no direct jump to Acceleration Bear without Distribution
    bear_idxs = np.where(states == "ACCELERATION_BEAR")[0]
    if len(bear_idxs) > 0:
        assert bear_idxs[0] > dist_idx, "Skipped DISTRIBUTION directly into ACCELERATION_BEAR."

# ==============================================================================
# 6. test_no_backward_mutation_under_stress
# ==============================================================================
def test_no_backward_mutation_under_stress():
    """
    Run stress scenario. Store structural_state copy.
    Append additional synthetic future bars. Re-run full pipeline.
    Compare prefix to assert no historical state changed.
    """
    # Baseline Scenario
    n_base = 25
    closes_base = np.arange(10, 10 + n_base, dtype=float)
    highs_base = closes_base + 1.0
    lows_base = closes_base - 1.0
    
    for i in [3, 8, 13, 18]: highs_base[i] += 2.0
    for i in [5, 10, 15, 20]: lows_base[i] -= 2.0
        
    sh_base, sl_base = detect_swings(highs_base, lows_base)
    events_base = classify_events(highs_base, lows_base, closes_base, sh_base, sl_base)
    states_base = compute_structural_state(events_base)
    
    # Stressed Extrapolation
    n_stress = 15
    closes_stress = np.full(n_stress, 5.0) # Massive crash
    highs_stress = np.full(n_stress, 6.0)
    lows_stress = np.full(n_stress, 4.0)
    
    closes_ext = np.concatenate([closes_base, closes_stress])
    highs_ext = np.concatenate([highs_base, highs_stress])
    lows_ext = np.concatenate([lows_base, lows_stress])
    
    # Cause extreme swings in the appended future
    highs_ext[30] = 50.0 
    lows_ext[35] = 1.0
    
    sh_ext, sl_ext = detect_swings(highs_ext, lows_ext)
    events_ext = classify_events(highs_ext, lows_ext, closes_ext, sh_ext, sl_ext)
    states_ext = compute_structural_state(events_ext)
    
    prefix_states = states_ext[:n_base]
    
    if not np.array_equal(states_base, prefix_states):
        # We find exactly where the mutation occurred
        for i in range(n_base):
            if states_base[i] != prefix_states[i]:
                raise AssertionError(f"Backward mutation detected at index {i}. Original: {states_base[i]}, Mutated: {prefix_states[i]}")

# ==============================================================================
# "Level 2 Structural Stress Tests validate transition topology,
# buffer discipline, recursion purity,
# and structural invariants under adversarial regimes."
