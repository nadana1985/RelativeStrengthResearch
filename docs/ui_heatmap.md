# L6_STRUCTURAL_HEATMAP_UI — Elite Specification

## 1. SPEC (PRODUCT DEFINITION)

### Goal
Render a high-performance, deterministic GitHub-style calendar/timeline heatmap of structural states, integrated with CTLE age/phase data.

### Features
- **F1 — State Visualization**: Deterministic color mapping (Emerald 500/300, Orange 400, Red 500).
- **F2 — Transition Indicators**: Blue-500 dot for `is_transition == true`.
- **F3 — CTLE Overlay**: Visual rings representing regime phase (Early, Confirmed, Late).
- **F4 — Elite Zoom Levels**:
    - **Daily**: 1:1 row-to-cell mapping.
    - **Compressed (1:3)**: Pick the *last* day of each 3-day window.
    - **Weekly (1:7)**: Pick the *last* day of each weekly window.
    - **Note**: NO aggregation/averaging. Deterministic sampling ONLY.
- **F5 — Visual Streaks**: Glow effect for 5+ HH, saturation spike for 5+ LL.
- **F6 — Performance**: Virtualized scroll using `@tanstack/react-virtual` for 1000+ data points.
- **F7 — Tooltip/Interactions**: `@floating-ui/react` for rich hover, Click for expanded analysis.

---

## 2. CONTRACT (DATA MODEL)

```typescript
export interface HeatmapCell {
  timestamp: number;
  date: string;
  state: "HH" | "HL" | "LH" | "LL";
  is_transition: boolean;
  event: string | null;
  ohlc: {
    open: number;
    high: number;
    low: number;
    close: number;
  };
  ctle: {
    delta_t: number | null;
    phase: "EARLY" | "CONFIRMED" | "LATE" | "NONE" | null;
  };
}

export interface HeatmapResponse {
  data: {
    symbol: string;
    resolution: string;
    cells: HeatmapCell[];
  };
  meta: {
    l2_hash: string;
    l26_hash: string;
    l4b_hash: string | null;
  };
}
```

---

## 3. DOCS (UI ARCHITECTURE)

### Data Architecture
- **Inertia**: Data is stored as an immutable base array.
- **Derived View**: `visibleData` is derived using a `useMemo` sampling strategy based on the `zoomLevel` stride.
- **Windowing**: `HeatmapGrid` uses virtualization to ensure only the visible slice of the timeline is present in the DOM.

### Rendering Rules
- **Selection Rule**: Zoomed-out views always pick the *last* index of the stride window.
- **Consistency**: Tooltips always show the raw API values of the selected day.
- **Streak Detection**: Calculated in the derivation layer to avoid redundant work in the cell component.
