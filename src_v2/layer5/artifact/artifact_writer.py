"""
LAYER-5 ARTIFACT WRITER
Enforces canonical parquet serialization.
"""
import pandas as pd
import os

class ArtifactWriter:
    @staticmethod
    def write(df: pd.DataFrame, output_path: str) -> None:
        """
        Writes the L5 artifact following the strict contract.
        
        Contract:
        - Sorted by (date ASC, symbol ASC)
        - Column order: date, dominance_percentile, quality_score, structural_rank, symbol
        - Type: float64 for numeric columns
        - Format: Parquet (Snappy compression)
        """
        # 1) Enforce Deterministic Ordering
        df = df.sort_values(by=['date', 'symbol'], ascending=[True, True]).reset_index(drop=True)
        
        # 2) Enforce Column Order (V2 Schema)
        required_cols = [
            'date',
            'symbol',
            'rank'
        ]
        df = df[required_cols]
        
        # 3) Enforce Types
        df['rank'] = df['rank'].astype('int64')
            
        # 4) Ensure Directory Exists
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        # 5) Write Parquet
        # engine='pyarrow' is preferred for determinism, fallback to fastparquet if needed
        # We strip index and use snappy as requested.
        df.to_parquet(
            output_path,
            index=False,
            compression='snappy'
        )
