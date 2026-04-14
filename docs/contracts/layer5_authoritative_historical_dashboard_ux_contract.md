DEPRECATED — Replaced by layer5_ux_contract_v2.md — 2026-02-18

# LAYER 5 — AUTHORITATIVE HISTORICAL DASHBOARD
## UX CONTRACT v1.0 (FROZEN SPECIFICATION)
## Cross-Asset Evaluation System

STATUS: AUTHORITATIVE
SCOPE: HISTORICAL ONLY (NO LIVE CALCULATION)
OWNERSHIP: STRUCTURAL GOVERNANCE LAYER
DEPENDENCIES:
- layer5_dashboard_governance_contract.md
- layer5_dashboard_data_contract.md
- layer5_output_schema.md
- layer5_metric_contract.md
- layer5_invariants.md

---------------------------------------------------------------------

1. PURPOSE

Layer 5 is the authoritative historical visualization layer of the system.

It is the single source of structural truth for:

- Layer 2.6 Regime States
- Layer 4 CTLE Execution Logic
- Layer 2.7 Cross-Asset Validation
- Regime-Aligned Performance Attribution

Layer 5 does not compute.
Layer 5 does not infer.
Layer 5 does not smooth.
Layer 5 only renders frozen, versioned structural data.

---------------------------------------------------------------------

2. CORE PRINCIPLES

2.1 Deterministic Rendering  
Every rendered state must correspond exactly to stored artifact values.

2.2 Layer Segregation  
Structural layers must not visually override or mutate one another.

2.3 Time Primacy  
Time is the dominant axis. No visualization may distort temporal continuity.

2.4 Audit Readiness  
Every rendered state must be inspectable at bar-level granularity.

2.5 Role Adaptation  
UI visibility may change by audience mode.  
Data integrity may not.

---------------------------------------------------------------------

3. LAYOUT ARCHITECTURE (MANDATORY)

------------------------------------------------------------
HEADER
------------------------------------------------------------
Asset | Timeframe | Dataset Version | Model Version | Mode

------------------------------------------------------------
TIME NAVIGATION BAR
------------------------------------------------------------
Zoom Controls | Scrubber | Jump to Date | Jump to Regime

------------------------------------------------------------
MULTI-LAYER STACK (SHARED TIME AXIS)
------------------------------------------------------------
Row 1  : Price + Layer 2.6 Regime Background
Row 2  : CTLE State
Row 3  : Relative Strength / Factor Alignment
Row 4  : Volume / Structural Confirmation
Row 5  : Execution Duration Windows

------------------------------------------------------------
REGIME KPI PANEL
------------------------------------------------------------
Dynamic, Context-Aware (artifact-derived only)

------------------------------------------------------------
FORENSIC INSPECTION PANEL
------------------------------------------------------------
Bar-Level Structural Disclosure

All sections are mandatory.

---------------------------------------------------------------------

4. LAYER RENDERING CONTRACT

4.1 ROW 1 — PRICE + LAYER 2.6 REGIME

Must include:
- Candlestick or OHLC line
- Deterministic regime background shading
- Explicit regime transition markers
- Bootstrap zone identification

Rules:
- Regime boundary must align exactly with state index.
- No gradient blending across regimes.
- No interpolation of regime boundaries.
- Background opacity must not conceal price data.

4.2 ROW 2 — CTLE (LAYER 4)

Must include:
- Execution state
- Entry window highlight
- Exit markers
- Conflict flag indicator

Rules:
- Execution layer must not override regime shading.
- Entry/exit markers must align exactly with execution index.

4.3 ROW 3 — RELATIVE STRENGTH

Must include:
- RS value or alignment state
- Divergence marker (if applicable)

4.4 ROW 4 — VOLUME CONFIRMATION

Must include:
- Volume bars
- Confirmation spikes
- Structural validation markers

4.5 ROW 5 — EXECUTION DURATION WINDOWS

Must include:
- Start date
- End date
- Trade identifier
- Regime alignment score

Duration bars must not distort time scale.

---------------------------------------------------------------------

5. TIME NAVIGATION CONTRACT

Mandatory Controls:
- Zoom In / Zoom Out
- Scroll / Drag
- Jump to Specific Date
- Jump to Regime Start
- Jump to Execution Start

Behavior Rules:
- Zoom must preserve regime boundary integrity.
- Aggregation must not distort transition indices.
- Regime transitions must remain visible at all zoom levels.
- No time compression that hides structural state changes.

---------------------------------------------------------------------

6. REGIME KPI PANEL

Activated when:
- A regime block is selected
OR
- A time window is selected

Must Display:
- Regime Name
- Start Date
- End Date
- Duration
- Return %
- Maximum Drawdown
- Sharpe Ratio
- Trade Count (if applicable)
- Win Rate (if applicable)
- Average Trade Duration
- Cross-Asset Alignment Score

Rules:
- KPIs must derive strictly from frozen dataset.
- No live recomputation allowed.
- KPI source version must be displayed.

---------------------------------------------------------------------

7. FORENSIC INSPECTION PANEL

Activated on:
- Bar click
- Cursor lock mode

Must Display:
- Exact timestamp
- Layer 2.6 state
- CTLE state
- RS value
- Volume metrics
- Transition flags
- Bootstrap flag
- Validation flags

Rules:
- Must reflect frozen dataset values only.
- Any mismatch must trigger PARITY WARNING.

---------------------------------------------------------------------

8. AUDIENCE MODES (VISIBILITY CONTROL ONLY)

Mode A — INTERNAL QUANT
Mode B — EXECUTIVE REPORTING
Mode C — INVESTOR PRESENTATION
Mode D — PUBLIC EDUCATIONAL

All modes:
- Use identical dataset.
- Alter visibility only.
- Must not alter computation.

---------------------------------------------------------------------

9. DATA INTEGRITY REQUIREMENTS

Layer 5 must:

- Load from read-only frozen dataset.
- Display dataset version ID.
- Display model version ID.
- Display generation timestamp.
- Prevent live recalculation.
- Prevent silent data refresh.

---------------------------------------------------------------------

10. PERFORMANCE REQUIREMENTS

Must support:
- 10+ years daily data without lag.
- 1M+ intraday rows in zoomed mode.
- Cross-asset switching under 500ms.
- Deterministic render under heavy zoom.

No smoothing.
No adaptive aggregation.
No state mutation.

---------------------------------------------------------------------

11. VISUAL HIERARCHY (NON-NEGOTIABLE)

Priority Order:

1. Regime
2. Execution
3. Relative Strength
4. Volume Confirmation
5. KPI Context

No lower-priority layer may visually dominate higher-priority layer.

---------------------------------------------------------------------

12. FAILURE STATES

System must detect and visibly display:

- State misalignment
- Missing data
- Dataset version mismatch
- Execution/regime parity conflict

Failure must:
- Be visible
- Be non-dismissable without acknowledgement
- Be logged

---------------------------------------------------------------------

13. COMPLIANCE DECLARATION

Layer 5 represents:

"The single authoritative historical structural truth surface of the system."

All exports must originate from Layer 5 rendering context.

No external reproduction may bypass this layer.

---------------------------------------------------------------------

END OF DOCUMENT
LAYER 5 UX CONTRACT v1.0
FROZEN
AUTHORITATIVE
