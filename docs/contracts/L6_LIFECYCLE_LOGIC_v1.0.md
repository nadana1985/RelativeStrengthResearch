## 2. SOURCE OF TRUTH (STRICT)

| Component | Definition |
| :--- | :--- |
| **source_of_truth** | `L5.rank` |
| **derived_metric** | `dominance_percentile` |
| **mapping** | `rank` → `percentile` → `threshold` |

---

## 3. DERIVATION PARAMETERS (FIXED)

| Parameter | Value | Description |
| :--- | :--- | :--- |
| **Threshold T** | 0.70 | Minimum percentile to confirm strength. |
| **Allowed States** | BULL, ACCELERATION | Valid L2.6 structural states. |

---

## 4. DETERMINISM & ALIGNMENT LOCK (MANDATORY)

To ensure bitwise identical results and prevent forward leakage:

### 4.1 Strict State Alignment
- **Rule**: `structural_state[t_daily]` MUST be forward-filled ONLY from the last confirmed weekly close where `t_weekly <= t_daily`.
- **Prohibition**: Never use a future weekly value (e.g., from the end of the current week) to interpret the current daily state.

### 4.2 Engine Determinism
1.  **Strict Sort**: Explicitly sort all input dataframes by `["symbol", "date"]`.
2.  **Index Reset**: Reset index with `drop=True` after sorting.
3.  **Ordered Grouping**: Iterate over unique sorted dates to avoid implicit groupby ordering.

---

## 5. CORE LOGIC: `strength_start_ts`

The `strength_start_ts` represents the **beginning of the current active regime**.

### 3.1 Algorithm
For a given symbol at timestamp `t_current`:

1.  Identify all timestamps `t <= t_current`.
2.  Iterate backwards from `t_current`:
3.  Check if `dominance_percentile(t) >= 70` AND `structural_state(t) IN [BULL, ACCELERATION]`.
4.  If the condition is **BROKEN** (drops below 70 OR state becomes defensive/range):
    -   The `strength_start_ts` is the **first** timestamp where the condition was consistently met prior to the break.

### 5.2 Reset Condition (Explicit)
The `strength_start_ts` MUST be reset to `null` (or `0`) immediately if:
- `dominance_percentile` drops BELOW Threshold T (0.70).
OR
- `structural_state` exits `[BULL, ACCELERATION]`.

> [!IMPORTANT]
> **Hard Reset Enforcement**: L6 v1.0 does NOT implement "flicker protection" or grace periods. Any 1-day violation of the strength condition results in an immediate lifecycle reset to preserve deterministic interpretation.

---

## 4. REGIME PHASE CLASSIFICATION

Based on `event_age_days = (t_current - strength_start_ts) / 86400000`:

| Phase | Bound | UX Label |
| :--- | :--- | :--- |
| **EARLY** | `age <= 3` | Fresh Entry |
| **MID** | `3 < age <= 10` | Confirmed Trend |
| **LATE** | `age > 10` | Mature Dominance |

---

## 5. EXAMPLE CASE
1.  **Mar 25**: dominance=72, state=BULL (Regime Starts) -> `strength_start_ts` = Mar 25
2.  **Mar 26**: dominance=75, state=ACCELERATION -> `age` = 1 (EARLY)
3.  **Mar 28**: dominance=68, state=BULL (Condition Fails) -> `regime_phase` = FAILED (if persists)
4.  **Mar 30**: dominance=80, state=ACCELERATION (Regime Restarts) -> `strength_start_ts` = Mar 30
