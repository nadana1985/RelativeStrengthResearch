import pandas as pd
import os
import json
import hashlib
from typing import Optional, Dict, Any
from src_v2.ux_read_model.data_loader import DataLoader
from src_v2.ux_read_model.lifecycle import LifecycleEngine

class ProjectionEngine:
    CACHE_DIR = "data/ui_cache"

    def __init__(self, project_root: str, snapshot: Optional[Dict[str, Any]] = None):
        self.project_root = project_root
        self.loader = DataLoader(project_root, snapshot)
        os.makedirs(os.path.join(project_root, self.CACHE_DIR), exist_ok=True)

    def run(self, l5_path: str, l2_7_dir: str, l2_6_dir: str, 
            l5_hash: str, l27_hash: str, l26_hash: str,
            force_recompute=False) -> pd.DataFrame:
        """
        Runs the L6 projection logic (v1.0: L5, L2.6, L2.7).
        Now uses authoritative hashes passed from the registry for cache invalidation.
        """
        # Deterministic Cache Key based on authoritative hashes
        cache_key = hashlib.sha256((l5_hash + l27_hash + l26_hash).encode()).hexdigest()
        cache_path = os.path.join(self.project_root, self.CACHE_DIR, f"l6_projection_{cache_key}.parquet")

        if not force_recompute and os.path.exists(cache_path):
            print(f"[INFO] Using cached L6 projection: {cache_path}")
            return pd.read_parquet(cache_path)

        # 2) Load Upstream Data
        l5_df, _ = self.loader.load_l5(l5_path)
        l2_7_df, _ = self.loader.load_l2_7(l2_7_dir)
        
        # Handle L2.6 Weekly -> Daily Alignment
        # SINGLE SOURCE OF TRUTH alignment call
        l2_6_weekly_df, _ = self.loader.load_l2_6_weekly_state(l2_6_dir)
        
        # Define the official daily grid from L5 universe anchor
        daily_grid = l5_df[['date', 'symbol']].copy()
        l2_6_daily_aligned = self.loader.align_structural_states_systemic(daily_grid, l2_6_weekly_df)

        print("[INFO] Joining upstream artifacts...")
        # Join: L5 (Anchor) + L2.7 (Daily Quality) + L2.6 (Weekly -> Daily State)
        # CRITICAL: All joins are LEFT to ensure len(output) == len(L5_anchor)
        merged_df = pd.merge(l5_df, l2_7_df, on=['date', 'symbol'], how='left')
        merged_df = pd.merge(merged_df, l2_6_daily_aligned, on=['date', 'symbol'], how='left')
        
        # 3) Compute Phase 9 Lifecycle (Pure Function)
        print("[INFO] Computing Phase 9 lifecycle metadata...")
        l6_df = LifecycleEngine.derive_lifecycle(merged_df)

        # 4) Write Ephemeral Cache (Non-governed)
        l6_df.to_parquet(cache_path, index=False)
        print(f"[INFO] Wrote L6 projection to cache: {cache_path}")
        
        return l6_df
