# Layer 5 — Streamlit Implementation Contract

**Status**: ACTIVE — Streamlit Bound to UX v1.4
**Date**: 2026-02-18
**Context**: Constitutional Binding of Streamlit Dashboard to Layer 5 UX Rules.

------------------------------------------------------------
## SECTION 1 — Rendering Authority & Precision
------------------------------------------------------------

All Streamlit components must render data directly from:

- **L2.6 Outputs** (Regime State)
- **L2.7 Outputs** (Metric Scores)
- **L4B Outputs** (CTLE Results)
- **Canonical Dominance Artifact** (Layer 5 Final Dataset)

**Allowed Transformations (Display Only)**:
- Sorting for display purposes.
- Filtering via explicit UI controls.
- Numeric rounding for visual formatting.
- Visual scaling (e.g., axis range fixing).
- Theme and styling adjustments.

**Forbidden Mutations (Structural)**:
- Altering any underlying structural value.
- Recomputing CTLE magnitudes or percentile ranks.
- Recomputing Dominance percentiles or ranks.
- Overriding percentile values.
- Injecting derived metrics not present in the source artifacts.

**Distinction**: The UI is a **Display Transformer**, not a **Data Mutator**.

------------------------------------------------------------
## SECTION 2 — Provisional Zone Enforcement (Mandatory)
------------------------------------------------------------

To ensure trader cognition of data latency:

1.  **Detection**: Streamlit must derive `global_max_date` dynamically from the loaded structural dataset.
2.  **Definition**: The Provisional Zone is defined as the **last 3 structural weeks** (T-3 Confirmation Window) from `global_max_date`.
    - This is derived from the structural dataset cadence (Weekly).
    - It is not strictly calendar-day based but period-based.
3.  **Visuals**:
    - This zone must be visually distinguished (e.g., shaded background) on **all** time-series charts.
    - Styling must be consistent across Price, RS, CTLE, and Volume panels.
4.  **Tooltip**: Hovering over data points in this zone must display: **"Status: Provisional (T-3 Confirmation Pending)"**.
5.  **Enforcement**: This styling is mandatory and cannot be disabled by user configuration or UI toggles.

------------------------------------------------------------
## SECTION 3 — Label Lock Rules
------------------------------------------------------------

The following UI labels are **Constitutionally Fixed** and must match exactly:

- **"Dominance Percentile (0–100)"**
- **"CTLE Raw Divergence Magnitude"**
- **"CTLE Divergence Rank (0–100)"**
- **"Market Expansion / Contraction (Dispersion)"**

**Change Protocol**: Modifying any of these labels requires a formal **UX Contract Version Bump** and a corresponding **System State Amendment**.

------------------------------------------------------------
## SECTION 4 — Event Annotation Logic
------------------------------------------------------------

Extreme Event Markers must:

1.  **Dynamic Loading**: Events must be loaded dynamically from the `contracts/audit/extreme_event_regime_stress_test.md` artifact (or its JSON derivative).
2.  **Graceful Failure**: If the artifact is missing or malformed, the UI must **NOT CRASH**. It should simply disable annotations.
3.  **No Hardcoding**: Hardcoding specific event dates (e.g., "2020-03-16") in the source code is forbidden.

------------------------------------------------------------
## SECTION 5 — State Isolation
------------------------------------------------------------

To prevent "ghost" data or repainting:

- **Session State**: Streamlit `st.session_state` must NOT cache mutated versions of structural values.
- **Immutability**: The canonical dataset must be treated as read-only.
- **No GUI computation**: CTLE values and Dominance composites must NOT be recomputed in the browser session.

Streamlit is strictly for **Visualization**, not Computation.

------------------------------------------------------------
## SECTION 6 — Zero-Recalculation Constraint
------------------------------------------------------------

Requirement:

- **No On-the-Fly Calculation**: The Streamlit application must NEVER recompute:
    - Layer 2.6 (Regime)
    - Layer 2.7 (Metrics)
    - Layer 4B (CTLE)
    - Layer 5 (Dominance)
- **Pre-Computation**: All displayed structural data must originate from pre-computed, static Parquet/JSON artifacts.
- **Logic**: No structural logic (e.g., fractal detection, dominance weighting) is permitted to execute at render time.

------------------------------------------------------------
## SECTION 7 — Audit Compliance
------------------------------------------------------------

Referencing `contracts/audit/layer5_ux_v1_4_validation.md`, the dashboard must pass:

1.  **Determinism**: Output hashes must remain unchanged by UI rendering logic.
2.  **Visibility**: Provisional zones must be clearly visible.
3.  **Compliance**: Labels must match Section 3 exactly.
4.  **CTLE Safety**: Visual separation between Raw Scores and Percentile Ranks must be enforced.

------------------------------------------------------------
## SECTION 8 — Amendment Rule
------------------------------------------------------------

Any fundamental redesign of the UI layout or logic requires:

1.  **UX Contract Update**
2.  **Version Bump** (e.g., v1.4 -> v1.5)
3.  **Governance Approval**

Silent UI updates that alter structural perception are **Forbidden**.

------------------------------------------------------------
**Signed**: Antigravity (Agentic Mode)
**Verified**: 2026-02-18
**Amendment Note**: Streamlit Governance Alignment — T-3 Confirmation Window Standardized.
