import pandas as pd
import numpy as np
from typing import List, Dict, Optional, Tuple

class CTLEEngine:
    """
    CTLE v2: Event-Driven Lead/Lag Detection Engine.
    Detects structural transitions in Daily and Weekly timeframes (RS domain).
    Weekly = Master Clock.
    """

    BULL_STATES = {"HIGHER_HIGH", "HIGHER_LOW", "HH", "HL"}
    BEAR_STATES = {"LOWER_LOW", "LOWER_HIGH", "LL", "LH"}

    def _get_direction(self, state: str) -> Optional[str]:
        if state in self.BULL_STATES:
            return "BULL"
        if state in self.BEAR_STATES:
            return "BEAR"
        return None

    def _detect_transitions(self, timestamps: List[int], states: List[str]) -> List[Dict]:
        """Returns list of transition events: {timestamp, direction, index}."""
        transitions = []
        last_dir = None
        for i, state in enumerate(states):
            current_dir = self._get_direction(state)
            if current_dir and current_dir != last_dir:
                transitions.append({
                    "ts": timestamps[i],
                    "direction": current_dir,
                    "index": i
                })
                last_dir = current_dir
        return transitions

    def run(self, l26_daily: pd.DataFrame, l26_weekly: pd.DataFrame) -> pd.DataFrame:
        """
        Main entry point for symbol panel execution.
        l26_daily: DataFrame [ts_ms, symbol, state]
        l26_weekly: DataFrame [ts_ms, symbol, state]
        """
        all_results = []
        symbols = sorted(l26_daily['symbol'].unique())

        for symbol in symbols:
            df_d = l26_daily[l26_daily['symbol'] == symbol].sort_values('ts_ms')
            df_w = l26_weekly[l26_weekly['symbol'] == symbol].sort_values('ts_ms')

            if df_w.empty:
                continue

            # Detect transitions
            d_trans = self._detect_transitions(df_d['ts_ms'].tolist(), df_d['state'].tolist())
            w_trans = self._detect_transitions(df_w['ts_ms'].tolist(), df_w['state'].tolist())

            # Map daily transitions to matching weekly transitions
            # Matching: first t_w >= t_d with SAME direction
            events = []
            for dt in d_trans:
                t_d = dt['ts']
                direction = dt['direction']

                # Find first matching weekly transition
                match_w = next((wt for wt in w_trans if wt['ts'] >= t_d and wt['direction'] == direction), None)
                t_w = match_w['ts'] if match_w else None

                # Find next daily transition (to detect Failure before match_w)
                # Next transition index in d_trans
                curr_idx_in_d = d_trans.index(dt)
                next_dt = d_trans[curr_idx_in_d + 1] if curr_idx_in_d < len(d_trans) - 1 else None
                
                events.append({
                    "t_daily": t_d,
                    "t_weekly": t_w,
                    "direction": direction,
                    "next_t_daily": next_dt['ts'] if next_dt else None,
                    "next_direction": next_dt['direction'] if next_dt else None
                })

            # Now build the time series for this symbol based on df_w (Weekly Master Clock)
            symbol_records = []
            for _, row in df_w.iterrows():
                current_time = row['ts_ms']
                current_weekly_state = row['state']
                
                # Get latest daily state as of current_time
                d_state_row = df_d[df_d['ts_ms'] <= current_time]
                current_daily_state = d_state_row['state'].iloc[-1] if not d_state_row.empty else "UNKNOWN"

                # Select latest VALID event
                # Valid = has not FAILED as of current_time
                valid_event = None
                for ev in reversed(events):
                    if ev['t_daily'] > current_time:
                        continue
                    
                    # Check Failure: opposite daily transition before matched weekly
                    # "Before" means t_failure < t_weekly OR if t_weekly hasn't happened yet, it's pending.
                    # Wait, if t_weekly exists and is <= current_time, we check if a failure occurred BEFORE t_weekly.
                    # If t_weekly > current_time (pending), we check if a failure occurred BEFORE current_time.
                    
                    is_failed = False
                    # A failure is an opposite transition that occurs AFTER t_daily but BEFORE t_weekly
                    # If t_weekly is None, it means it hasn't happened in the dataset yet.
                    
                    # Search for any transition that happened after t_daily but <= min(t_weekly or current_time)
                    # and has opposite direction.
                    limit = ev['t_weekly'] if ev['t_weekly'] is not None else float('inf')
                    
                    # Find any daily transition after this one that happens before the weekly match
                    fail_trans = [d for d in d_trans if d['ts'] > ev['t_daily'] and d['ts'] < limit and d['direction'] != ev['direction']]
                    
                    if fail_trans:
                        # Event failed at fail_trans[0]['ts']
                        failure_ts = fail_trans[0]['ts']
                        if current_time >= failure_ts:
                            is_failed = True
                    
                    if not is_failed:
                        valid_event = ev
                        break

                if not valid_event:
                    continue

                # Classify Regime Phase
                # 1. FAILED - Not possible here because we filtered for VALID above.
                # However, if we wanted to output FAILED rows, we would.
                
                t_d = valid_event['t_daily']
                t_w = valid_event['t_weekly']
                direction = valid_event['direction']
                
                # Logic from user:
                # EARLY: no weekly yet (or t_w > current_time)
                # CONFIRMED: t_w <= current_time and daily/weekly states align
                # LATE: weekly strong and daily opposite
                
                phase = "UNKNOWN"
                if t_w is None or t_w > current_time:
                    phase = "EARLY"
                else:
                    # t_w <= current_time
                    daily_dir = self._get_direction(current_daily_state)
                    weekly_dir = self._get_direction(current_weekly_state)
                    
                    if daily_dir == weekly_dir:
                        phase = "CONFIRMED"
                    elif weekly_dir == direction and daily_dir != weekly_dir:
                        phase = "LATE"
                    else:
                        # Fallback
                        phase = "CONFIRMED" if daily_dir == direction else "LATE"

                # Compute delta_t in days
                if t_w is not None and t_w <= current_time:
                    delta_ms = t_w - t_d
                else:
                    delta_ms = current_time - t_d
                
                delta_t_days = float(delta_ms) / (1000.0 * 60 * 60 * 24)
                event_age_days = float(current_time - t_d) / (1000.0 * 60 * 60 * 24)

                symbol_records.append({
                    "date": pd.to_datetime(current_time, unit="ms", utc=True).strftime("%Y-%m-%d"),
                    "symbol": symbol,
                    "delta_t": delta_t_days,
                    "regime_phase": phase,
                    "event_timestamp": t_d,
                    "event_age": event_age_days
                })

            all_results.extend(symbol_records)

        result_df = pd.DataFrame(all_results)
        if result_df.empty:
            return pd.DataFrame(columns=["date", "symbol", "delta_t", "regime_phase", "event_timestamp", "event_age"])
        
        # 10. Enforce output sort order BEFORE return
        result_df = result_df.sort_values(["date", "symbol"]).reset_index(drop=True)

        return result_df

def run_ctle_panel(l26_daily: pd.DataFrame, l26_weekly: pd.DataFrame) -> pd.DataFrame:
    """Wrapper for CTLEEngine."""
    engine = CTLEEngine()
    return engine.run(l26_daily, l26_weekly)
