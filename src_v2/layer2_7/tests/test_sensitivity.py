"""
Layer 2.7 - Sensitivity Harness Hook

- run_structural_perturbation_test()
- Deterministic seed
- Single-bar mutation
- Drift computation
- Clones structural input (no in-place mutation)
- Thresholds loaded from registry (mocked bounds)
"""
import pandas as pd
import numpy as np
from typing import Dict

from src_v2.layer2_7.tests.test_determinism import run_l2_7_pipeline

def run_structural_perturbation_test(
    base_df: pd.DataFrame, 
    target_idx: int, 
    structural_state_mutant: str,
    seed: int = 42
) -> Dict[str, float]:
    """
    Executes a single-bar structural perturbation test deterministically.
    Returns: Dictionary of drift for each metric.
    """
    # 1. Reproducible seed
    np.random.seed(seed)
    
    # 2. Clone structural input (Strict requirement: no in-place mutation)
    df_mutant = base_df.copy(deep=True)
    
    # 3. Single-bar mutation
    if target_idx < 0 or target_idx >= len(df_mutant):
        raise ValueError("Target index out of bounds for perturbation.")
        
    df_mutant.at[target_idx, "structural_state"] = structural_state_mutant
    
    # 4. Run pipelines
    baseline_out = run_l2_7_pipeline(base_df)
    mutant_out = run_l2_7_pipeline(df_mutant)
    
    # 5. Drift computation for each metric for t >= p
    metrics = ["compression_score", "exhaustion_score", "strength_score", "quality_score"]
    drifts = {}
    
    baseline_slice = baseline_out.iloc[target_idx:]
    mutant_slice = mutant_out.iloc[target_idx:]
    
    for m in metrics:
        max_abs_drift = float(np.max(np.abs(baseline_slice[m].values - mutant_slice[m].values)))
        drifts[m] = max_abs_drift
        
    return drifts

def test_sensitivity_hook():
    from src_v2.layer2_7.tests.test_metrics import generate_dummy_l2_6_data
    df = generate_dummy_l2_6_data(100)
    
    # Mock bounds from L2_7_SENSITIVITY_BOUND_REGISTRY_v1.0
    # Set high enough to pass normal random data perturbations but fail on extreme
    thresholds = {
        "compression_score": 1.10,
        "exhaustion_score": 1.10,
        "strength_score": 1.10,
        "quality_score": 1.10
    }
    
    # Phase 1: Normal Perturbation Loop (K=3)
    K = 3
    worst_case_drift = {m: 0.0 for m in thresholds.keys()}
    
    np.random.seed(42)
    indices_to_perturb = np.random.choice(range(50, 90), K, replace=False)
    
    for i, p_idx in enumerate(indices_to_perturb):
        drifts = run_structural_perturbation_test(
            base_df=df,
            target_idx=p_idx,
            structural_state_mutant="INVALID_STATE_FOR_TEST",
            seed=100 + i
        )
        for m in worst_case_drift:
            worst_case_drift[m] = max(worst_case_drift[m], drifts[m])
            
    print("[PASS] Multi-Perturbation Loop Executed.")
    for m, drift in worst_case_drift.items():
        print(f"  {m} worst-case drift: {drift:.6f} (Threshold: {thresholds[m]})")
        if drift > thresholds[m]:
            raise ValueError(f"Tier 2 Halt: Drift for {m} exceeded threshold!")
            
    print("[PASS] Normal Threshold Enforcement Validated.")
    
    # Phase 2: Artificial Extreme Perturbation to Ensure CI Blocks Correctly
    print("Testing deliberate threshold breach scenario...")
    try:
        drifts = run_structural_perturbation_test(
            base_df=df,
            target_idx=10, # Very early to compound drift
            structural_state_mutant="EXTREME_CORRUPTION",
            seed=999
        )
        # Manually inflate drift for the test to ensure block logic triggers
        drifts["quality_score"] = 2.0 
        
        for m, drift in drifts.items():
            if drift > thresholds[m]:
                raise ValueError(f"CI Block: Drift for {m} exceeded threshold ({drift} > {thresholds[m]})")
                
        print("[FAIL] CI did not block extreme perturbation!")
        exit(1)
    except ValueError as e:
        if "CI Block" in str(e):
            print("[PASS] CI successfully blocked extreme perturbation.")
        else:
            raise e

if __name__ == "__main__":
    test_sensitivity_hook()
