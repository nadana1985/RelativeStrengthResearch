import numpy as np

from .transition_matrix import ConstitutionalViolation, SWING_WINDOW_N

def classify_events(highs: np.ndarray, lows: np.ndarray, closes: np.ndarray, swing_high_flags: np.ndarray, swing_low_flags: np.ndarray):
    n = len(closes)
    events = np.empty(n, dtype=object)
    
    last_sh_val = np.nan
    last_sl_val = np.nan
    
    for i in range(n):
        is_sh = (swing_high_flags[i] == 1)
        is_sl = (swing_low_flags[i] == 1)
        
        struct_break_up = False
        struct_break_down = False
        higher_high = False
        lower_high = False
        higher_low = False
        lower_low = False
        
        # Skip classification for NaN closes, mark as UNDEFINED (NaN-neutral)
        if np.isnan(closes[i]):
            events[i] = "UNDEFINED"
            continue

        if i > 0 and not np.isnan(closes[i-1]):
            if not np.isnan(last_sh_val):
                if closes[i] > last_sh_val and closes[i-1] <= last_sh_val:
                    struct_break_up = True
            
            if not np.isnan(last_sl_val):
                if closes[i] < last_sl_val and closes[i-1] >= last_sl_val:
                    struct_break_down = True
                
        if is_sh:
            val = highs[i - SWING_WINDOW_N]
            if not np.isnan(val):
                if np.isnan(last_sh_val) or val > last_sh_val:
                    higher_high = True
                else:
                    lower_high = True
                    
        if is_sl:
            val = lows[i - SWING_WINDOW_N]
            if not np.isnan(val):
                if np.isnan(last_sl_val) or val < last_sl_val:
                    lower_low = True
                else:
                    higher_low = True
                    
        if is_sh:
            sh_val = highs[i - SWING_WINDOW_N]
            if not np.isnan(sh_val):
                last_sh_val = sh_val
        if is_sl:
            sl_val = lows[i - SWING_WINDOW_N]
            if not np.isnan(sl_val):
                last_sl_val = sl_val
            
        if struct_break_up and struct_break_down:
            if closes[i] >= closes[i-1]:
                events[i] = "STRUCTURE_BREAK_UP"
            else:
                events[i] = "STRUCTURE_BREAK_DOWN"
        elif struct_break_up:
            events[i] = "STRUCTURE_BREAK_UP"
        elif struct_break_down:
            events[i] = "STRUCTURE_BREAK_DOWN"
        elif higher_high and lower_low:
            if closes[i] >= closes[i-1]:
                events[i] = "HIGHER_HIGH_CONFIRMED"
            else:
                events[i] = "LOWER_LOW_CONFIRMED"
        elif higher_high:
            events[i] = "HIGHER_HIGH_CONFIRMED"
        elif lower_low:
            events[i] = "LOWER_LOW_CONFIRMED"
        elif higher_low and lower_high:
            if closes[i] >= closes[i-1]:
                events[i] = "HIGHER_LOW_CONFIRMED"
            else:
                events[i] = "LOWER_HIGH_CONFIRMED"
        elif higher_low:
            events[i] = "HIGHER_LOW_CONFIRMED"
        elif lower_high:
            events[i] = "LOWER_HIGH_CONFIRMED"
        else:
            events[i] = "RANGE_BEHAVIOR"
            
    return events
