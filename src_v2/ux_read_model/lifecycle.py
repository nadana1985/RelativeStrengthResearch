import pandas as pd
import numpy as np

pd.set_option('future.no_silent_downcasting', True)

class LifecycleEngine:
    # Thresholds: We now use BOTH dominance percentile AND structural state
    DOMINANCE_THRESHOLD = 0.70
    ALLOWED_STATES = ['BULL', 'ACCELERATION']

    @staticmethod
    def derive_lifecycle(df: pd.DataFrame) -> pd.DataFrame:
        """
        Derives lifecycle metadata with Explicit Reset Conditions.
        Logic: rank -> percentile -> threshold -> strength_start_ts.
        """
        # 1) Determinism Lock: Explicit Sorting & Index Reset
        df = df.sort_values(['symbol', 'date']).reset_index(drop=True)
        
        # 2) Calculate Derived Percentile (NOT canonical L5 field)
        total_assets = df.groupby('date')['symbol'].transform('count')
        df['dominance_percentile'] = 1 - (df['rank'] / total_assets)
        
        # 3) Identify Strength Condition (Rank-Stable Threshold)
        # condition = (percentile >= 0.70) AND (state IN ALLOWED_STATES)
        df['is_strong'] = (
            (df['dominance_percentile'] >= LifecycleEngine.DOMINANCE_THRESHOLD) &
            (df['structural_state'].isin(LifecycleEngine.ALLOWED_STATES))
        )
        
        # 4) Calculate strength_start_ts with Hard Reset Logic
        results = []
        for symbol, group in df.groupby('symbol', sort=True):
            group = group.sort_values('date').reset_index(drop=True)
            
            # Hard Reset: If 'is_strong' becomes False, the regime ENDS immediately.
            # No grace period or flicker protection is allowed in v1.0.
            group['regime_change'] = group['is_strong'].diff().fillna(group['is_strong'].iloc[0])
            group['regime_id'] = (group['regime_change'] != 0).cumsum()
            
            group['date_dt'] = pd.to_datetime(group['date'])
            # Map only to the start date of the CURRENT active (is_strong=True) block
            block_starts = group[group['is_strong']].groupby('regime_id')['date_dt'].min()
            
            group['strength_start_ts'] = group['regime_id'].map(block_starts).fillna(0).astype(np.int64) // 10**6
            results.append(group)
            
        final_df = pd.concat(results).sort_values(['date', 'symbol']).reset_index(drop=True)
        
        # 5) Derive event_age_days & regime_phase
        current_ts = pd.to_datetime(final_df['date']).astype(np.int64) // 10**6
        final_df['event_age_days'] = (current_ts - final_df['strength_start_ts']) // 86400
        
        # Handle cases with no active regime
        mask = final_df['strength_start_ts'] == 0
        final_df.loc[mask, 'event_age_days'] = -1
        final_df.loc[mask, 'regime_phase'] = 'NONE'
        
        # Classification (EARLY/MID/LATE)
        active_mask = ~mask
        final_df.loc[active_mask & (final_df['event_age_days'] <= 3), 'regime_phase'] = 'EARLY'
        final_df.loc[active_mask & (final_df['event_age_days'] > 3) & (final_df['event_age_days'] <= 10), 'regime_phase'] = 'MID'
        final_df.loc[active_mask & (final_df['event_age_days'] > 10), 'regime_phase'] = 'LATE'

        # Cleanup
        final_df = final_df.drop(columns=['regime_change', 'regime_id', 'date_dt', 'is_strong'])
        return final_df
