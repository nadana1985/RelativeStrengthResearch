# Layer 4 Forensic Inspection Report

## STEP 1 — FUNCTION DISCOVERY

1. **Primary Function**:
   `compute_layer4(asset_symbol, window_start_iso, window_end_iso)` in `src/layer4.py`.

2. **Helper Functions**:
   - `ms_to_iso(ts_ms)`: Converts millisecond timestamp to ISO string (UTC).
   - `iso_to_ms(iso_str)`: Converts ISO string to millisecond timestamp.
   - `match_time_series(dict_a, dict_b, dict_c)`: Returns sorted lists of values for keys present in all input dicts (Strict Intersection).
   - `compute_log_returns(prices)`: Calculates $ln(P_t / P_{t-1})$. $r_0 = 0.0$.
   - `calculate_correlation(series_a, series_b)`: Wraps `statistics.correlation`.
   - `load_candles(filepath)` (from `src.layer2.computation`): Loads raw JSON candle data into `{timestamp: close_price}` dict.

---------------------------------------------------

## STEP 2 — DATA FLOW TRACE

1. **BTC Loading**: Loaded from `data/raw/BTCUSDT.json` via `load_candles` (Daily Close Prices).
2. **Asset Loading**: Loaded from `data/raw/{ASSET}USDT.json` via `load_candles` (Daily Close Prices).
3. **L2 Loading**: Loaded from `data/derived/layer2/{ASSET}_vs_BTC.json`. Extracts `relative_value` (Ratio).
4. **Alignment**:
   - Timestamps are strictly intersected across BTC, Asset, and L2 data.
   - Only days where ALL THREE sources have data are kept.
   - Data is sorted by timestamp.
5. **Effective Window**: Inclusive of Start and End parameters, bounded by available data intersection.

**Trace Stats (Example on SANTOS, 2024-01-01 to 2024-06-01):**
- **Start date used**: 2024-01-01T00:00:00Z
- **End date used**: 2024-06-01T00:00:00Z
- **First aligned date**: 2024-01-01T00:00:00Z
- **Last aligned date**: 2024-06-01T00:00:00Z
- **Number of aligned rows**: 153

---------------------------------------------------

## STEP 3 — RETURN DEFINITIONS

1. **BTC Return**: **Log Return**
   Formula: $r_t = \ln(P_{end} / P_{start})$

2. **Ratio Return**: **Log Return**
   Formula: $r_t = \ln(Ratio_{end} / Ratio_{start})$

3. **Daily Returns (for Vol/Corr)**:
   - BTC: Log returns of daily closes: $\ln(P_t / P_{t-1})$
   - Ratio: Log returns of daily ratios: $\ln(R_t / R_{t-1})$

---------------------------------------------------

## STEP 4 — CORRELATION DEFINITION

1. **Series A**: Daily **Ratio** Log Returns ($\ln(R_t/R_{t-1})$). Sliced `[1:]`.
2. **Series B**: Daily **BTC** Log Returns ($\ln(P_t/P_{t-1})$). Sliced `[1:]`.
3. **Construction**: Computed on the fully aligned intersection of days.
4. **Length**: $N-1$ (where $N$ is number of aligned days).
5. **NaN Handling**: Implicitly dropped during alignment (missing days) or assumed 0.0 (if price 0, though practically impossible).
6. **Correlation Method**: **Full Window Pearson Correlation**.
   Formula: `statistics.correlation(Series A, Series B)`

---------------------------------------------------

## STEP 5 — CLASSIFICATION LOGIC

**Regime Classification**:
- Threshold $\sigma_{thresh} = \text{stdev}(daily\_ret\_btc) \times \sqrt{N}$
- `BTC_UP` if $r_{btc\_total} > \sigma_{thresh}$
- `BTC_DOWN` if $r_{btc\_total} < -\sigma_{thresh}$
- Else `BTC_FLAT`

**ANTI_BTC Classification Decision Tree**:
1. Check **Regime**: Must be `BTC_DOWN`.
2. Check **Correlation**: Must be $\rho < 0$.
3. Check **Anti-Fragile Score**: $S_{anti} > 0$.
   - $S_{anti} = r_{ratio\_total} - |r_{btc\_total}|$

**Exact Logic Implemented**:
```python
if regime == "BTC_DOWN":
    s_anti = r_alt_btc_total - abs(r_btc_total)
    if rho < 0:
        if s_anti > 0:
            classification = "ANTI_BTC"
        else:
            classification = "WEAK"
    else:
        classification = "WEAK"
```

---------------------------------------------------

## STEP 6 — SEMANTIC VALIDATION

**Current Implementation Measures:**
- **Correlation**: Measures if the *Ratio* moves opposite to BTC. Negative correlation means when BTC falls, the Ratio rises (Alt outperforms BTC relative change). This is mathematically correct for Relative Strength.
- **S_anti > 0**:
  - Implies $r_{ratio} > |r_{btc}|$.
  - Since $r_{btc} < 0$ in `BTC_DOWN`, $|r_{btc}| = -r_{btc}$.
  - $r_{ratio} = r_{alt} - r_{btc}$ (Log properties).
  - Condition: $(r_{alt} - r_{btc}) > -r_{btc}$.
  - Simplifies to: **$r_{alt} > 0$**.

**Conclusion**:
The current implementation of `ANTI_BTC` requires the Asset to have a **Positive Absolute Return** (USD) during the specific window where BTC had a significant crash (`BTC_DOWN`).

**Is "ANTI_BTC" semantically correct?**
- **YES**, if the definition is "Asset goes UP when BTC goes DOWN".
- **NO**, if the definition matches standard "Anti-Beta" which usually implies just "Asset does NOT go down as much as BTC" (i.e. Low or Negative Correlation without strict positive return requirement).

The current definition is **extremely strict**: The asset must generate profit in USD terms during a BTC crash.

**Recommendation**:
The name `ANTI_BTC` is appropriate for such a strong condition ("Anti" = Opposite direction). If the intent was looser (e.g. "Hedging" or "Outperforming"), the condition $S_{anti} > 0$ might be too strict. But primarily, the name fits the implemented math: **BTC goes Down, Asset goes Up.**
