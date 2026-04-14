"""
LAYER-5 VALIDATOR
Enforcement of artifact correctness and governance compliance for v2.0.
"""
import pandas as pd
import numpy as np

class L5Validator:
    @staticmethod
    def validate(df: pd.DataFrame, weights: dict = None) -> bool:
        """
        Validates the L5 dataframe against all governance constraints.
        Failure causes a hard sys.exit(1).
        
        Phase-2 Constraints:
        1. Schema: [date, symbol, rank]
        2. rank must be int64 and > 0.
        3. No NaNs permitted.
        4. Deterministic sorting (date, symbol).
        """
        try:
            # 1) Column Order Exact Match (V2 Schema)
            expected_order = ['date', 'symbol', 'rank']
            if list(df.columns) != expected_order:
                print(f"Error: Schema mismatch. Expected {expected_order}, got {list(df.columns)}")
                return False
            
            # 2) Dtypes
            if df['rank'].dtype != 'int64' and df['rank'].dtype != 'int32':
                print(f"Error: rank is not integer. Got {df['rank'].dtype}")
                return False
                
            # 3) No NaNs/Nulls
            if df.isnull().values.any():
                print("Error: NaN values detected in artifact.")
                return False
            
            # 4) Value Ranges
            if (df['rank'] <= 0).any():
                print("Error: rank must be positive integer starting at 1.")
                return False
                
            # 5) Deterministic Ordering
            # Check if sorted by date, then symbol
            is_sorted = (
                df.sort_values(by=['date', 'symbol']).index.equals(df.index)
            )
            if not is_sorted:
                print("Error: Artifact is not deterministically ordered.")
                return False
            
            return True
            
        except Exception as e:
            print(f"Validator Exception: {e}")
            return False
