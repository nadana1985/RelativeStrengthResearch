# Layer 4 — CTLE UX Contract
File: layer4_ctle_ux_contract.md
Version: 1.0
Status: UX Authority
Depends On:
    - layer4_ctle_research_spec_v1_1.md
    - layer4_ctle_implementation_contract.md
    - layer4_ctle_execution_orchestration_spec.md

--------------------------------------------------
1. Purpose
--------------------------------------------------

This contract defines the User Experience layer for CTLE Mode
inside the existing Layer 4 UI.

The UX layer must:

- Reflect frozen CTLE engine output
- Not alter mathematical definitions
- Not re-compute rankings client-side
- Not mix structural segments
- Not introduce new thresholds

The UX layer is purely a visualization and interaction layer.

--------------------------------------------------
2. Mode Definition
--------------------------------------------------

Layer 4 must support two modes:

1. INCEPTION_ALIGNED (existing behavior)
2. CTLE_MODE (new stress-leadership mode)

Mode selection must be controlled by a dropdown
in the top-right corner of the Layer 4 UI.

Default mode: INCEPTION_ALIGNED

--------------------------------------------------
3. CTLE Mode Activation Rules
--------------------------------------------------

When CTLE_MODE is selected:

- UI switches to BEAR segment scope
- Only BEAR_ACCELERATION and BEAR_RECOVERY segments allowed
- Rolling window controls are disabled
- No cross-segment ranking allowed
- Percentiles are displayed exactly as computed by backend

If BTC is not currently in a BEAR structural state:

Display banner:

"CTLE inactive — BTC not in BEAR structural state."

--------------------------------------------------
4. Sidebar Behavior (CTLE Mode)
--------------------------------------------------

Disable:
- Min Window Days
- Effective Overlap

Enable:
- Structural Segment Selector

Segment dropdown must show:

Format:
YYYY-MM-DD → YYYY-MM-DD | STATE

Sorted newest to oldest.

Below selector display:

- BTC Log Return
- Segment Length (trading days)
- Qualified Asset Count

No additional filters allowed that modify CTLE qualification.

--------------------------------------------------
5. Main Panel — CTLE Results Table
--------------------------------------------------

Display only qualified assets.

Columns (in order):

- Rank (derived from CTLE_Score descending)
- Asset Symbol
- CTLE Level
- CTLE Score
- RS Slope
- RS Acceleration
- Dominance Ratio
- Breakout Position

Sorting:
Primary: CTLE_Score descending
Secondary: asset_symbol alphabetical (deterministic)

Color Coding:

CTLE-3 → Dark Green badge
CTLE-2 → Medium Green badge
CTLE-1 → Light Green badge

No non-qualified assets displayed.

--------------------------------------------------
6. Asset Drilldown View
--------------------------------------------------

When user clicks an asset:

Display:

- BTC weekly structure overlay
- Asset price chart
- Relative Strength line (Asset / BTC)
- Breakout marker
- Dominance-highlighted periods

All chart annotations must match backend-computed values.

No recalculation allowed in UI.

--------------------------------------------------
7. Segment Isolation Rule
--------------------------------------------------

When user switches segments:

- Entire table refreshes
- Percentiles remain segment-scoped
- No data carried between segments

No cumulative or blended metrics allowed.

--------------------------------------------------
8. API Contract
--------------------------------------------------

Frontend must consume endpoint:

GET /layer4/ctle?segment_id=...

Response must include:

- segment metadata
- qualified assets
- all 20 CTLE output columns

Frontend must not compute percentile, levels, or qualification.

--------------------------------------------------
9. Prohibited Actions
--------------------------------------------------

CTLE UX must NOT:

- Modify dominance threshold
- Modify percentile formula
- Compare CTLE scores across segments
- Display assets that failed qualification
- Merge BEAR segments

--------------------------------------------------
10. UX Identity
--------------------------------------------------

CTLE Mode represents:

"Stress Leadership Scanner"

Visual styling recommendation:

- Subtle red accent for BEAR context
- Clear regime banner
- Prominent CTLE-3 highlighting

--------------------------------------------------
11. Compliance
--------------------------------------------------

This UX layer must strictly reflect engine output.

Any change in logic requires:

- New CTLE version
- Updated contracts
- Validation protocol execution

Status: Approved for Implementation
