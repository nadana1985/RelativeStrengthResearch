LAYER 4 — DYNAMIC ANALYSIS WINDOW UI CONTRACT (VERBATIM)
Purpose

The Dynamic Analysis Window allows users to recompute Layer-4 metrics for any user-defined historical date range, enabling factual inspection of asset behavior versus BTC during that specific window.

This is an analysis action, not a filter.

Core Principle (Non-Negotiable)

Any change to the analysis date range MUST trigger a fresh Layer-4 computation.
The UI must never alter displayed metrics without recomputation.

Separation of Concerns (MANDATORY)

The UI MUST clearly separate:

1. Filters (Visibility Only)

Do NOT change calculations

Do NOT change BTC regime

Do NOT change returns

2. Dynamic Analysis Window (Recomputation)

Changes the math

Changes BTC regime

Changes Effective Window

Changes classifications

These two concerns MUST NOT be merged.

Dynamic Analysis Window — UI ELEMENT
Label (exact)
Analyze Performance During

Controls

Start Date Picker (YYYY-MM)

End Date Picker (YYYY-MM)

Action Button: Run Analysis

Tooltip (verbatim)

Recomputes Layer-4 metrics for the selected date range.
This changes BTC regime, returns, and classifications.

Date Picker Rules (STRICT)

Input type MUST be month

Format MUST be YYYY-MM

No full timestamps

No locale-specific formats

User may enter any valid historical range

Analysis Trigger Rules
Behavior

Changing dates alone → NO effect

Clicking Run Analysis → MANDATORY recomputation

This prevents accidental or ambiguous state changes.

Dynamic Analysis Window — Mathematical Definition

For each asset:

analysis_start = max(user_start_date, asset_inception_date)
analysis_end   = user_end_date


If:

analysis_start >= analysis_end


→ Asset is excluded from this run.

Required Recomputations (MANDATORY)

When Dynamic Analysis is run, Layer-4 MUST recompute:

BTC regime (UP / FLAT / DOWN)

BTC return

BTC volatility (σ)

ALT/BTC return

Correlation (ρ)

Classification

Effective Window

No cached values from previous runs may be reused.

Effective Window (Display Rule)
Column: Effective Window

Must display:

YYYY-MM → YYYY-MM


Representing:

analysis_start → analysis_end


This replaces any previous window for the current view.

Asset Table Behavior (Post-Analysis)

Table reflects newly computed results

Row order remains alphabetical (A → Z)

No ranking by performance

No sorting by return

Filters (Unaffected by Analysis)

Filters remain visibility-only:

Classification

BTC Regime

Asset Inception Year

Min Window Days

Filters apply after analysis results are loaded.

Explicitly Forbidden UI Behavior

The UI MUST NOT:

Recompute metrics in JavaScript

Slice or interpolate existing results

Modify Effective Window without recomputation

Change BTC regime without rerunning Layer-4

Present “partial window” results as full analysis

Auto-run analysis on date change

Mix results from different analysis windows

Required User Feedback

After analysis completes, UI MUST display:

Analysis Window: <YYYY-MM> → <YYYY-MM>


And optionally:

Recomputed on: <timestamp>

Backend / Pipeline Contract

The UI MUST:

Invoke Layer-4 via CLI or API with:

--start <user_start>
--end   <user_end>


Load only the newly generated Layer-4 output

Treat Layer-4 as the single source of truth

Integrity & Reproducibility

Each analysis run MUST produce deterministic outputs

Integrity checksum MUST be displayed per asset

Identical inputs MUST produce identical outputs

Mandatory Disclaimer (Footer — Verbatim)

Layer-4 displays historical relative behavior versus BTC.
It does not provide predictions, signals, or investment advice.
BTC_FLAT regimes intentionally suppress relative conclusions.

Final Contract Statement (VERBATIM)

Dynamic Analysis Window is a recomputation control, not a filter.
Any UI that changes analysis dates without rerunning Layer-4 is invalid.

--------------------------------------------------
CTLE_RESEARCH Mode (Regime Anchored)
--------------------------------------------------

Layer 4 supports an alternate evaluation mode:
CTLE_RESEARCH

When activated:

1. Identify BTC regime segments classified as:
   FALLING or CHOPPY_FALLING

2. For each regime segment:
   Compute divergence metrics for all assets

3. Assign CTLE classification and score

4. Rank assets by CTLE_Score within segment

CTLE mode does not replace standard ranking mode.
It operates as an alternate branch.

Dates must be derived from regime boundaries only.
No static date inputs allowed in this mode.

