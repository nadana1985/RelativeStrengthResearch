DEPRECATED — Replaced by layer5_ux_contract_v2.md — 2026-02-18

# Layer 5 – Authoritative Historical Dashboard UX Contract
STATUS: AUTHORITATIVE
SCOPE: Historical Structural Dominance Visualization
DATA SOURCE: Frozen Layer 5 Artifact Only

---------------------------------------------------------------------

1. UX PHILOSOPHY

Layer 5 Dashboard is:

- Deterministic
- Artifact-driven
- Cross-sectional
- Regime-aware
- Non-mutative

The UI must not:
- Recompute dominance
- Smooth values
- Re-rank
- Modify percentile values
- Access upstream raw layers

It renders artifact values exactly.

---------------------------------------------------------------------

2. GLOBAL HEADER (MANDATORY)

Dashboard must display:

- Certification Hash
- Artifact Date
- Validation Timestamp
- Total Symbols
- Mean universe_size

If hash validation fails:
→ Dashboard must refuse to load.

(Refer: governance_contract.md)

---------------------------------------------------------------------

3. REQUIRED PANELS

3.1 Date Navigator
- Scrollable timeline
- Regime markers
- Jump-to-date
- No forward-looking data

3.2 Cross-Section Snapshot Table
Columns:
- symbol
- regime
- dominance_score
- structural_rank
- universe_size
- percentile components

Rules:
- Sorted by structural_rank
- Deterministic ordering
- No smoothing
- No re-ranking

3.3 Dominance Histogram
- Cross-sectional distribution per selected date
- Reflect artifact values exactly
- No bin adjustment based on lookahead

3.4 Asset Drilldown Chart
- Time-series of dominance_score
- Overlay regime segments
- No recalculation
- No smoothing
- No cross-date ranking

3.5 Cross-Section Heatmap
- Date (x-axis)
- Symbol (y-axis)
- dominance_score color scale
- Must use fixed [0–100] scale

3.6 Rotation Monitor
- Rank persistence
- Top-N rotation tracking
- Based solely on stored structural_rank

---------------------------------------------------------------------

4. TIME BEHAVIOR RULES

- Ranking must be per-date only.
- No cross-date percentile logic.
- No forward-fill.
- No interpolation.
- Sparse dates must render correctly.

Zoom must not:
- Alter dominance_score
- Alter ranking
- Hide regime transitions

---------------------------------------------------------------------

5. VISUAL RULES

- dominance_score color scale fixed [0–100]
- No adaptive color scaling
- No gradient smoothing
- Regime labels must match artifact exactly
- Bootstrap periods must be visually distinct

---------------------------------------------------------------------

6. INTERACTION RULES

On date select:
- Snapshot table updates
- Histogram updates
- Heatmap cursor syncs

On symbol select:
- Drilldown chart updates

All updates must reflect artifact only.

---------------------------------------------------------------------

7. STRICT PROHIBITIONS

Dashboard must never:

- Recompute percentile
- Recompute composite score
- Recompute weights
- Modify universe_size
- Modify structural_rank
- Access raw JSON
- Recalculate CTLE
- Apply smoothing

---------------------------------------------------------------------

8. FAILURE HANDLING

If any of the following detected:
- Hash mismatch
- Duplicate index
- Schema mismatch
- Synthetic symbol
- Null dominance_score

Dashboard must:
- Refuse to render
- Display explicit error
- Log failure

---------------------------------------------------------------------

9. DETERMINISM GUARANTEE

Identical artifact input must produce identical UI output.

No UI randomness allowed.
No non-deterministic ordering allowed.

---------------------------------------------------------------------

END OF CONTRACT
Layer 5 Dashboard UI Contract – Frozen
