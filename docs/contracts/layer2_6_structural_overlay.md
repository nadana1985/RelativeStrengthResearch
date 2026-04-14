# Layer 2.6 — Structural Regime Overlay
Version: 1.1
Status: Authority Locked
Contract_Version: L2.6_RS_WEEKLY_v1
Event_Definition_Version: L2.6_EVENTS_v1
Depends On: Layer 2.5 (Reactive Regime)
Feeds: Layer 4 (Universal Leadership Engine), Layer 2.7 (Quality Metrics)

--------------------------------------------------
1. Purpose
--------------------------------------------------

Layer 2.6 converts reactive daily regime labels
from Layer 2.5 into stable, macro-structural
cycle states.

It removed micro-flips and enforces structural
confirmation using Weekly fractal logic.

Primary timeframe for structural anchoring: Weekly (1W).
Weekly data is derived from Daily (1D).
No separate 1W ingestion allowed.

--------------------------------------------------
2. Weekly Construction (Resolution Governance)
--------------------------------------------------

L2.6 operates strictly at WEEKLY resolution.

Aggregation rules (Relative Strength OHLC):
- Frequency: W-MON
- Timezone: UTC
- Label: left
- Closed: left

RS-OHLC is derived from RS series ($R_t$):
- open  = first $R_t$ in week
- high  = max $R_t$ in week
- low   = min $R_t$ in week
- close = last $R_t$ in week

No transformation allowed:
- no smoothing
- no normalization
- no interpolation

Rolling 7-day windows are not allowed.

--------------------------------------------------
3. Fractal Swing Detection (Weekly)
--------------------------------------------------

Fractal depth = 2 candles on each side (N=2).

Swing High at index i if:
High[i-2], High[i-1] < High[i] > High[i+1], High[i+2]

Swing Low defined symmetrically.

Fractal is confirmed only after 2 future weeks.

--------------------------------------------------
4. Structural States (4-State Model)
--------------------------------------------------

STATE ∈ {
    HIGHER_HIGH,
    HIGHER_LOW,
    LOWER_HIGH,
    LOWER_LOW
}

--------------------------------------------------
5. Event Space (8-Event Model)
--------------------------------------------------

EVENTS ∈ {
    HIGHER_HIGH_CONFIRMED,
    LOWER_HIGH_CONFIRMED,
    HIGHER_LOW_CONFIRMED,
    LOWER_LOW_CONFIRMED,
    STRUCTURE_BREAK_UP,
    STRUCTURE_BREAK_DOWN,
    RANGE_BEHAVIOR,
    UNDEFINED
}

--------------------------------------------------
6. NaN and UNDEFINED Behavior
--------------------------------------------------

NaN values in input must be preserved.
- NaN → UNDEFINED event
- UNDEFINED → Identity Transition (State Retention)

NaN must NOT:
- generate structure
- be imputed
- be removed

--------------------------------------------------
7. Transition Rules (Total Function)
--------------------------------------------------

The transition matrix (State x Event -> Next State) is a 
total function ensuring deterministic flow.

[Transition Table to be specified in technical sidecar]

--------------------------------------------------
8. Stability Rules
--------------------------------------------------

- No state change without confirmed fractal or structural break.
- Single-candle flips not allowed.
- No fixed lookback windows allowed.
- No return-threshold exits allowed.
- No hardcoded dates allowed.

--------------------------------------------------
9. Output Schema (Weekly)
--------------------------------------------------

For each weekly candle:

- Date (W-MON)
- Structural_State
- Reference_High
- Reference_Low
- Current_Swing_High (if exists)
- Current_Swing_Low (if exists)

--------------------------------------------------
10. Authority Constraints
--------------------------------------------------

- Structural timeframe = Weekly
- Fractal depth = 2
- Weekly derived from daily only
- Macro structure governs cycle transitions
- L2.6, L2.7, L5 MUST operate ONLY on RS domain levels ($R_t$).
- Use of price data beyond Layer 2 is forbidden.

--------------------------------------------------
11. Derived Data Storage Location
--------------------------------------------------

Layer 2.6 produces a derived weekly structural dataset.

Output directory:
    data/derived/layer2_6/

Artifact naming convention:
    structural_state__{sha256_hex}.json

--------------------------------------------------
12. Sidecar Lineage Hardening
--------------------------------------------------

All L2.6 artifacts must include in sidecar:
- domain: "RS_STATE_LEVEL"
- temporal_resolution: "weekly"
- resample_rule: "W-MON"
- timezone: "UTC"
- contract_version: "L2.6_RS_WEEKLY_v1"
- event_definition_version: "L2.6_EVENTS_v1"
- transition_matrix_version: [SHA256 of matrix]
- upstream_l2_sha: [SHA256 of L2 source]

--------------------------------------------------
13. Reproducibility Rule
--------------------------------------------------

Layer 2.6 output must be fully reproducible
from:
    data/derived/layer2/rs_output__{symbol_sha}.json

No external dependency allowed.
