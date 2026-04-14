"""
Layer 2.7 - Artifact Writer

Enforces Schema Contract:
- Deterministic column ordering
- Date ascending
- Float64 enforcement
- Snappy compression
- Transitional namespace
"""
import pandas as pd
import numpy as np
import os
import json
import hashlib
from src_v2.layer2_7.enforcement.validators import assert_no_nan

# Hard-coded schema contract (per User strengthening recommendation #5)
OUTPUT_COLUMNS = [
    "date",
    "compression_score",
    "exhaustion_score",
    "strength_score",
    "quality_score"
]

def write_l2_7_artifact(df: pd.DataFrame, output_dir: str, asset_id: str) -> str:
    """
    Writes Layer 2.7 artifact with strict schema discipline.
    """
    # 1. Hard-Code Column Selection and Ordering
    missing = set(OUTPUT_COLUMNS) - set(df.columns)
    if missing:
        raise ValueError(f"Tier 2 Halt: Missing output fields {missing}")
        
    df_out = df[OUTPUT_COLUMNS].copy()
    
    # 2. Date Ascending Sort
    df_out.sort_values(by="date", ascending=True, inplace=True)
    df_out.reset_index(drop=True, inplace=True)
    
    # 3. Float64 Enforcement for all metrics
    for col in OUTPUT_COLUMNS[1:]:
        df_out[col] = df_out[col].astype(np.float64)
            
    # 4. No NaN Enforcement
    assert_no_nan(df_out[OUTPUT_COLUMNS[1:]])
    
    # 5. Write to Transitional Namespace using Snappy
    os.makedirs(output_dir, exist_ok=True)
    file_path = os.path.join(output_dir, f"{asset_id}_L2_7_transitional.parquet")
    
    df_out.to_parquet(
        file_path,
        engine="pyarrow",
        compression="snappy",
        index=False
    )
    
    # 6. Embed Accumulator Policy in Artifact Sidecar (Active Governance Requirement)
    import types
    sidecar = {
        "artifact_sha256": hashlib.sha256(open(file_path, 'rb').read()).hexdigest(),
        "schema_version": "1.1",
        "metric_surface_version": "L2_7_METRIC_FORMAL_SURFACES_v1.1",
        "governance_state": "TRANSITIONAL",
        "metrics": {
            "compression_score": {"accumulator_policy": "REGIME_SCOPED"},
            "exhaustion_score": {"accumulator_policy": "REGIME_SCOPED"},
            "strength_score": {"accumulator_policy": "REGIME_SCOPED"},
            "quality_score": {"accumulator_policy": "REGIME_SCOPED"},
            "cleanliness": {"accumulator_policy": "REGIME_SCOPED"}
        }
    }
    
    sidecar_path = os.path.join(output_dir, f"{asset_id}_L2_7_transitional_sidecar.json")
    with open(sidecar_path, "w") as f:
        json.dump(sidecar, f, indent=2)
    
    return file_path
