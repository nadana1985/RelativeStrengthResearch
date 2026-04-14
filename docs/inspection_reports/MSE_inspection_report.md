# Market Structure Engine Inspection Report

**LAYER NAME:** Market Structure Engine (Layer 2.6)

## 1. EXECUTION AUTHORITY

- **True Authority:** `src/batch_layer2_6.py` (Class `Layer26BatchProcessor`)
- **Invocation:**
    - Called by `audit_runtime.py` (Key: `"Layer2.6"`)
    - Called by `bootstrap_pipeline.py` (Step 3)
- **Duplicate Scripts:**
    - `src/layer2_6/run_layer2_6.py`: Single-symbol execution script. Likely for development/debugging.
    - **Status:** Potential drift source if developers use it instead of batch.
- **Data Flow:**
    - Explicit pipeline step: `Legacy L2 -> L2.6 -> L2.7`.
    - **CRITICAL FINDING:** `batch_layer2_6.py` loads `data/raw/{SYMBOL}.json` directly. It does **NOT** consume Layer 2 output (`data/derived/layer2/`). It essentially parallels Layer 2 from raw data.
- **Dead/Drift Files:** `src/layer2_6/run_layer2_6.py` (Maintenance risk).

**CLASSIFICATION:** TRUE AUTHORITY (Batch Script).

## 2. INPUT / OUTPUT SURFACE

### Inputs
- **Source:** `data/raw/{SYMBOL}.json`
- **Format:** JSON (Binance Klines: `[Timestamp, Open, High, Low, Close, Volume, ...]`)
- **Resolution:** Daily (implied by 1D klines), Resampled to Weekly internal.
- **Schema Fields:** `timestamp`, `open`, `high`, `low`, `close`, `volume`.

### Outputs
- **Path:** `data/derived/layer2_6/{SYMBOL}_structural_weekly.parquet`
- **Format:** Parquet
- **Columns:**
    - `date` (Index, Weekly Start)
    - `open`, `high`, `low`, `close`, `volume`
    - `swing_high_flag`, `swing_low_flag`
    - `weekly_slope`
    - `structural_state`
    - `reference_high`, `reference_low`
- **Constraints:** Enforces `DatetimeIndex`, Sorts by Date.

## 3. MATHEMATICAL LOGIC & INVARIANTS

- **Fractal Logic:** 3-3 Fractal (Depth 3).
    - Logic: `High[i]` > `High[i-3]...High[i-1]` AND `High[i]` > `High[i+1]...High[i+3]`.
    - **Invariant:** A fractal at `T` is only confirmed at `T+3`.
- **State Transition Rules:**
    - Recursive State Machine (`StructuralStateMachine`).
    - States: `BOOTSTRAP`, `BEAR_ACCELERATION`, `BEAR_RECOVERY`, `BULL_ACCELERATION`, `BULL_DISTRIBUTION`.
    - **Null States:** `BOOTSTRAP` handles initialization. Filled with `BOOTSTRAP` string if null.
- **Lookahead Bias Check:**
    - **SAFE:** `structural_state.py` shifts fractal flags forward by 3 weeks (`shift(3)`).
        - `confirmed_swing_high` at `T` = `swing_high_flag` from `T-3`.
        - Requires data at `T` to confirm fractal at `T-3` was a peak (using `T-2, T-1, T`).
        - **Wait:** `fractal.py` loop creates flag at `i` but requires `i+3` data. So effectively `flag` at `i` is "future knowledge".
        - `shift(3)` moves this flag to `i+3`. So at `i+3`, we "know" `i` was a peak. This ALIGNS with reality.
- **Hidden Assumptions:**
    - Relies on sufficient history to resolve `BOOTSTRAP` state. Short history = Perpetual/Prolonged Bootstrap.

## 4. GOVERNANCE & DETERMINISM COMPLIANCE

- **Freeze Enforcement:** **YES**.
    - `batch_layer2_6.py` calls `get_freeze_timestamp_ms()`.
    - Truncates `df_daily` **BEFORE** resampling to weekly.
- **Determinism Risks:**
    - **Medium:** `df.resample('W-MON')` binning can shift based on Pandas versions/timestamps.
    - **Low:** Floating point `linregress` slope.
- **Timezone:** Fixed to UTC (`tz=timezone.utc`).

**CLASSIFICATION:** COMPLIANT (High Confidence).

## 5. DEPENDENCY & COUPLING ANALYSIS

- **Upstream:**
    - **Decoupled:** Does not rely on `Layer 2` output artifact.
    - **Coupled:** Rigid dependency on `data/raw` JSON schema (standard Binance format).
- **Downstream:**
    - **Strong Coupling:** `src/batch_layer2_7.py` (Layer 2.7) reads `layer2_6` Parquet.
    - **Schema Dependency:** L2.7 code explicitly requires `structural_state` column.
    - **Impact:** Renaming `structural_state` -> `market_regime` would break Layer 2.7 immediately.

## 6. ARTIFACT JUSTIFICATION AUDIT

- **Artifact:** `{SYMBOL}_structural_weekly.parquet`
- **Classification:** **CORE**.
    - Base truth for all higher-order derivatives (Regime Quality, CTLE, Dominance).
    - **Justification:** Weekly resolution is fundamental. Recomputing from daily on-the-fly in every downstream consumer would violate "Single Source of Truth" and invite drift.
- **Redundancy:** None. This is the only place structural state is defined.

## 7. COMPUTATIONAL & SCALABILITY PROFILE

- **Memory:** Loads full daily history per asset (~50KB per asset). **Low Risk**.
- **Time Complexity:**
    - Fractal Detection: $O(N)$ (Linear scan).
    - State Machine: $O(N)$ (Iterative Python loop).
- **Scalability:**
    - **Sequential Processing:** `batch_layer2_6.py` processes symbols one-by-one.
    - **Estimates:**
        - 100 assets: ~1 second.
        - 1,000 assets: ~10 seconds.
        - 10,000 assets: ~100 seconds.
    - **Bottleneck:** Python loop in `state_machine.process`. Not vectorizable due to recursive state dependence.

## 8. HISTORICAL ARTIFACT INTEGRITY

- **Path Dependence:** **HIGH**.
    - Recursive State Machine means `State[T]` depends on `State[T-1]`.
    - **Fragility:** Altering the *start date* of data (truncation) changes the `BOOTSTRAP` resolution point, which can flip the entire subsequent state sequence (e.g., Identifying a low as `Reference_Low` vs just a local low).
- **Repainting:**
    - **Safe:** Freeze enforcement prevents appending new data from changing *past* structure (assuming code logic holds).
- **Classification:** FRAGILE (Inherent to recursive logic).

## 9. SEMANTIC VERSION DRIFT

- **Enum Stability:** Hardcoded strings in `structural_state.py`.
    - `BEAR_ACCELERATION`, `BEAR_RECOVERY`, `BULL_ACCELERATION`, `BULL_DISTRIBUTION`.
- **Drift:** **STABLE**. No variations found.
- **Versioning:** Output artifacts lack metadata header/version tag.
- **Schema Documentation:** `contracts/layer2_6_structural_overlay.md` exists and matches code.

## 10. TRUTH OWNERSHIP CONFLICT

- **Formula Authority:** `src/layer2_6/fractal.py` & `structural_state.py`.
- **Schema Authority:** Implicit in `batch_layer2_6.py` export.
- **Execution Authority:** `batch_layer2_6.py`.
- **Governance:** `contracts/layer2_6_structural_overlay.md`.
- **Verdict:** **ALIGNED**.
    - Code implements Contract.
    - No "Split Brain" (e.g., SQL logic vs Python logic).
    - **Risk:** Implicit authority in `batch` script defining the final schema.

**FINAL INSPECTION STATUS:** PASSED (With Warnings on Path Dependence).
