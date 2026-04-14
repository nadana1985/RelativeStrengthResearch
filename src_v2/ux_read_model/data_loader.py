import pandas as pd
import json
import os
import glob
import hashlib
from typing import Optional, Dict, Any

class DataLoader:
    def __init__(self, project_root: str, snapshot: Optional[Dict[str, Any]] = None):
        self.project_root = project_root
        self.snapshot = snapshot

    @staticmethod
    def get_hash(path: str) -> str:
        """Computes SHA256 of a file."""
        hasher = hashlib.sha256()
        if os.path.isdir(path):
            # We should avoid this in L6, but keeping for compatibility if needed.
            # In a governed system, we use the snapshot hash.
            return "DIR_HASH_NOT_SUPPORTED"
        
        with open(path, 'rb') as fh:
            hasher.update(fh.read())
        return hasher.hexdigest()

    def load_l5(self, artifact_path: str) -> tuple[pd.DataFrame, str]:
        """Loads the L5 Final Ranking artifact and returns its hash."""
        df = pd.read_parquet(artifact_path)
        if 'date' in df.columns:
            df['date'] = pd.to_datetime(df['date']).dt.strftime('%Y-%m-%d')
        return df, self.get_hash(artifact_path)

    def load_l2_6_weekly_state(self, dir_path: str) -> tuple[pd.DataFrame, str]:
        """Loads L2.6 Weekly Structural States using the authoritative snapshot."""
        if not self.snapshot:
            raise RuntimeError("DataLoader requires an active snapshot for governed loading.")
            
        layer_files = self.snapshot.get("artifact_hash_map", {}).get("LAYER2_6", {})
        dfs = []
        for filename in layer_files.keys():
            full_path = os.path.join(dir_path, filename)
            if not os.path.exists(full_path):
                continue
            with open(full_path, 'r', encoding='utf-8') as fh:
                data = json.load(fh)
                dfs.append(pd.DataFrame({
                    'weekly_date': pd.to_datetime(data['timestamps'], unit='ms'),
                    'symbol': data['symbol'],
                    'structural_state': data['structural_states'],
                    'open_rs': data.get('open'),
                    'high_rs': data.get('high'),
                    'low_rs': data.get('low'),
                    'close_rs': data.get('close'),
                    'event': data.get('events')
                }))
        
        if not dfs:
            raise RuntimeError("No LAYER2_6 artifacts found via snapshot.")
            
        df = pd.concat(dfs).reset_index(drop=True)
        # Return the directory hash from the snapshot if we want, or just a dummy.
        # Lineage check is usually done at the layer level in the registry.
        return df, "governed"

    def load_l2_7(self, dir_path: str) -> tuple[pd.DataFrame, str]:
        """Loads L2.7 Quality Scores using the authoritative snapshot."""
        if not self.snapshot:
            raise RuntimeError("DataLoader requires an active snapshot for governed loading.")
            
        layer_files = self.snapshot.get("artifact_hash_map", {}).get("LAYER2_7", {})
        dfs = []
        for filename in layer_files.keys():
            full_path = os.path.join(dir_path, filename)
            if not os.path.exists(full_path):
                continue
            with open(full_path, 'r', encoding='utf-8') as fh:
                data = json.load(fh)
                dfs.append(pd.DataFrame({
                    'date': pd.to_datetime(data['timestamps'], unit='ms').strftime('%Y-%m-%d'),
                    'symbol': data['symbol'],
                    'quality_score': data['quality_scores']
                }))
        
        if not dfs:
             raise RuntimeError("No LAYER2_7 artifacts found via snapshot.")

        df = pd.concat(dfs).reset_index(drop=True)
        return df, "governed"

    def align_structural_states_systemic(self, daily_grid: pd.DataFrame, weekly_df: pd.DataFrame) -> pd.DataFrame:
        """
        Unified High-Integrity Alignment Logic.
        Implements piecewise-constant state persistence (ffill) with mandatory 'UNDEFINED' leading regions.
        Propagates ALL columns from weekly_df (structural_state, open_rs, high_rs, etc.)
        daily_grid: DataFrame with columns ['date', 'symbol'] where date is string or datetime.
        weekly_df: DataFrame with columns ['weekly_date', 'symbol', ...].
        """
        # 1. Normalize Timestamps for exact day-to-day joining
        daily_df = daily_grid.copy()
        daily_df['_join_date'] = pd.to_datetime(daily_df['date'])
        
        weekly_df = weekly_df.copy()
        weekly_df['_join_date'] = pd.to_datetime(weekly_df['weekly_date'])
        
        # Identify columns to propagate (excluding join keys)
        prop_cols = [c for c in weekly_df.columns if c not in ['_join_date', 'weekly_date', 'symbol']]
        
        # 2. Left Join (Preserve every record in the daily universe)
        merged = pd.merge(
            daily_df,
            weekly_df[['_join_date', 'symbol'] + prop_cols],
            on=['_join_date', 'symbol'],
            how='left'
        )
        
        # 3. Piecewise-Constant Propagation (ffill) per symbol
        merged = merged.sort_values(['symbol', '_join_date'])
        for col in prop_cols:
            # Regime columns (FFILL)
            if col in ['structural_state', 'open_rs', 'high_rs', 'low_rs', 'close_rs']:
                merged[col] = merged.groupby('symbol')[col].ffill()
                if col == 'structural_state':
                    merged[col] = merged[col].fillna("UNDEFINED")
            else:
                # Sparse columns (events) stay sparse
                pass
        
        # 5. Cleanup
        result = merged.drop(columns=['_join_date']).reset_index(drop=True)
        return result

    def load_l2_artifact(self, path: str) -> pd.DataFrame:
        """Loads a Layer 2 RS artifact and verifies its bitwise identity."""
        if not os.path.exists(path):
            raise FileNotFoundError(f"L2 artifact not found: {path}")
            
        # Verify hash against filename identity
        filename = os.path.basename(path)
        expected_hash = filename.split("__")[1].split(".")[0]
        actual_hash = self.get_hash(path)
        
        if actual_hash != expected_hash:
            raise RuntimeError(f"Governance Violation: Artifact hash drift detected for {filename}. Expected {expected_hash}, got {actual_hash}")

        with open(path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            df = pd.DataFrame({
                'timestamp': data['timestamps'],
                'open_rs': data['open_rs'],
                'high_rs': data['high_rs'],
                'low_rs': data['low_rs'],
                'close_rs': data['close_rs']
            })
            return df

    def load_l26_artifact(self, path: str) -> pd.DataFrame:
        """Loads a Layer 2.6 artifact and verifies its bitwise identity."""
        if not os.path.exists(path):
            raise FileNotFoundError(f"L2.6 artifact not found: {path}")
            
        filename = os.path.basename(path)
        expected_hash = filename.split("__")[1].split(".")[0]
        actual_hash = self.get_hash(path)
        
        if actual_hash != expected_hash:
            raise RuntimeError(f"Governance Violation: Artifact hash drift detected for {filename}")

        with open(path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            df = pd.DataFrame({
                'timestamp': data['timestamps'],
                'structural_state': data['structural_states'],
                'event': data.get('events', [''] * len(data['timestamps']))
            })
            return df

    def load_l4b_artifact(self, path: str) -> pd.DataFrame:
        """Loads a Layer 4B artifact and verifies its bitwise identity."""
        if not os.path.exists(path):
            raise FileNotFoundError(f"L4B artifact not found: {path}")
            
        filename = os.path.basename(path)
        expected_hash = filename.split("__")[1].split(".")[0]
        actual_hash = self.get_hash(path)
        
        if actual_hash != expected_hash:
            raise RuntimeError(f"Governance Violation: Artifact hash drift detected for {filename}")

        with open(path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            df = pd.DataFrame({
                'timestamp': data['timestamps'],
                'delta_t': data['delta_t'],
                'regime_phase': data['regime_phases']
            })
            return df

    def load_l2_8_artifact(self, path: str) -> dict:
        """Loads a Layer 2.8 extreme metrics artifact and verifies its bitwise identity."""
        if not os.path.exists(path):
            raise FileNotFoundError(f"L2.8 artifact not found: {path}")
            
        filename = os.path.basename(path)
        # extremes__{symbol}__{hash}.json
        parts = filename.split("__")
        if len(parts) < 3:
             raise ValueError(f"Invalid L2.8 filename: {filename}")
        expected_hash = parts[2].split(".")[0]
        actual_hash = self.get_hash(path)
        
        if actual_hash != expected_hash:
            raise RuntimeError(f"Governance Violation: Artifact hash drift detected for {filename}. Expected {expected_hash}, got {actual_hash}")

        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)

    def load_l2_8_all(self, dir_path: str) -> tuple[pd.DataFrame, str]:
        """Loads all LAYER2_8 extreme metrics Using the authoritative snapshot."""
        if not self.snapshot:
            raise RuntimeError("DataLoader requires an active snapshot for governed loading.")
            
        layer_files = self.snapshot.get("artifact_hash_map", {}).get("LAYER2_8", {})
        results = []
        for filename in layer_files.keys():
            full_path = os.path.join(dir_path, filename)
            if not os.path.exists(full_path):
                continue
            with open(full_path, 'r', encoding='utf-8') as fh:
                results.append(json.load(fh))
        
        if not results:
             raise RuntimeError("No LAYER2_8 artifacts found via snapshot.")

        df = pd.DataFrame(results)
        # Flatten yearly_extremes if needed, or keep as dicts
        return df, "governed"
