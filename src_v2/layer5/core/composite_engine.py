"""
LAYER-5 COMPOSITE ENGINE (v2.0)
Deterministic event prioritization engine with Phase-Safe legacy fallback.
"""
import pandas as pd
import numpy as np

class CompositeEngine:
    @staticmethod
    def run(
        l2_7_df: pd.DataFrame,
        l4b_df: pd.DataFrame,
        l2_6_df: pd.DataFrame,
        weights: dict = None  # Weights are now deprecated but kept for signature compatibility
    ) -> pd.DataFrame:
        """
        Executes the event prioritization ranking logic.
        
        Deterministic Rules:
        1. Adapter: Detects if CTLE v2 fields are present.
        2. Filtering: Removes regime_phase == 'FAILED' and quality_score < 0.5.
        3. Sorting: (Priority DESC, delta_t ASC, recency ASC, symbol ASC).
        4. No weighted sums, scoring formulas, or cross-metric ranking inputs allowed.
        """
        # Ensure deep copies to avoid side-effects
        l2_7_df = l2_7_df.copy()
        l4b_df = l4b_df.copy()
        l2_6_df = l2_6_df.copy()

        # 1) STRICT CTLE v2 ENFORCEMENT
        # L5 operates strictly on event-driven fields (delta_t, regime_phase).
        # Downstream schema enforces isolation by only requesting required_v2_fields.
        
        required_v2_fields = ['delta_t', 'regime_phase', 'event_timestamp', 'event_age']
        for field in required_v2_fields:
            assert field in l4b_df.columns, f"FATAL: Missing required CTLE v2 field: {field}"
        
        # 2) MERGE UPSTREAM DATA
        merged = pd.merge(l2_7_df, l2_6_df, on=['date', 'symbol'], how='inner')
        l4b_cols = ['date', 'symbol'] + required_v2_fields
        
        merged = pd.merge(merged, l4b_df[l4b_cols], on=['date', 'symbol'], how='left')

        # NO SYNTHETIC FALLBACKS ALLOWED
        # Upstream failure must propagate downstream (Exclude assets with missing CTLE data)
        merged = merged.dropna(subset=required_v2_fields)

        # 3) PHASE PRIORITY MAPPING (Only relevant for event mode)
        priority_map = {'EARLY': 3, 'CONFIRMED': 2, 'LATE': 1, 'FAILED': 0}
        merged['phase_priority'] = merged['regime_phase'].map(priority_map).fillna(0)

        # 4) CROSS-SECTIONAL EXECUTION (Per Date)
        results = []
        for date, group in merged.groupby('date'):
            group = group.copy()
            
            # MANDATORY FILTERING
            group = group[group['regime_phase'] != 'FAILED']
            
            # Global Quality Filter
            group = group[group['quality_score'] >= 0.5]

            N = len(group)
            if N == 0: continue

            # DETERMINISTIC SORTING
            # EVENT MODE: (Priority DESC > ΔT ASC > Recency ASC > Symbol ASC)
            current_clock_ms = pd.to_datetime(date).value // 10**6
            group['recency'] = current_clock_ms - group['event_timestamp']
            
            sort_cols = ['phase_priority', 'delta_t', 'recency', 'symbol']
            sort_ascending = [False, True, True, True]
            
            sorted_group = group.sort_values(by=sort_cols, ascending=sort_ascending).reset_index(drop=True)

            # CONSTRUCT RANK FOR SCHEMA COMPATIBILITY
            sorted_group['rank'] = (sorted_group.index + 1).astype(int)
            
            results.append(sorted_group)

        if not results: return pd.DataFrame()
        final_df = pd.concat(results).reset_index(drop=True)

        # 5) ENFORCE FINAL ARCHITECTURAL CONSTRAINTS
        final_df = final_df.sort_values(by=['date', 'symbol']).reset_index(drop=True)
        return final_df
