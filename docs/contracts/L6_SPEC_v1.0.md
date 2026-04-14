# L6_SPEC_v1.0 — UX Read Model Layer (Deterministic Replay Interface)

---

## 0. STATUS
* **Layer**: L6 (UX Read Model Layer)
* **Governance Tier**: Non-Governed (Read-Only)
* **Status**: AUTHORITATIVE SPECIFICATION
* **Last Modified**: 2026-03-29

---

## 1. PURPOSE
L6 provides a **time-indexed, read-only projection** of governed pipeline artifacts (L1–L5) for UI consumption. It serves as the bridge between the heavy computation layers (L1-L5) and the visualization requirements of the user dashboard.

**L6 enables:**
- Historical replay of system state.
- Hierarchical time navigation (Year → Month → Day).
- Lifecycle interpretation of asset dominance.

**L6 does NOT:**
- Modify, recompute, or persist upstream artifacts.
- Introduce new canonical data.
- Participate in governance validation.

---

## 2. CORE PRINCIPLE
> L6 is a **pure function of governed artifacts**.
> 
> `L6_output = f(L1, L2, L2.6, L2.7, L4B, L5)`

**Constraints:**
- Deterministic for identical inputs.
- No external state or side effects.
- No forward-filling or data synthesis.

---

## 3. INPUT CONTRACT (STRICT)

| Source Layer | Artifact Type | Required Fields |
| :--- | :--- | :--- |
| **L5** | Final Ranking | `date`, `symbol`, `rank` |
| **L2.7** | Quality Metric | `quality_score` |
| **L2.6 Weekly** | Structural State | `structural_state` |

---

L6 performs **semantic reconstruction** of the L5 rank to provide a UX-friendly percentile.

### 4.1 Dominance Percentile Formula
`dominance_percentile = 1 - (rank / total_assets_per_date)`

> [!WARNING]
> **Rank-Percentile Instability**: Percentile is **contextual (per-date)** and NOT cross-time comparable. If the universe size changes, the same rank may result in a different percentile. UI components must display the **rank** alongside the percentile for clarity.

> [!IMPORTANT]
> **Derived Approximation**: This field is NOT a canonical L5 field. It is a derived approximation used strictly for UX visualization.

---

## 5. OUTPUT VIEWS

### 5.1 DAY VIEW (Primary Snapshot)
Cross-sectional snapshot of all assets for a given day.
- **Granularity**: Daily
- **Key Feature**: Lifecycle metadata integration.

### 5.2 MONTH VIEW (Calendar)
Daily leaderboard summary per month.
- **Granularity**: Daily
- **Key Feature**: Top-5 dominant assets per day (Default).

### 5.3 YEAR VIEW (Aggregated)
Monthly performance/dominance aggregation across the year.
- **Granularity**: Monthly
- **Metric**: `mean_dominance` = Average of the daily mean dominance of the Top-5 assets.
- **Key Feature**: Monthly top asset identification.

---

## 6. DETERMINISM REQUIREMENT
For an identical set of input artifacts, L6 MUST produce bitwise-identical JSON/Parquet outputs. Any change to the projection logic (metadata derivation) requires a v1.1+ version increment.

---

## 7. STORAGE & CACHING RULES
- **Allowed**: In-memory computation, Ephemeral caching in `data/ui_cache/`.
- **Prohibited**: Writing into governed namespaces (`data/derived/layer1..5/`).
- **Cache Invalidation (Strict)**:
  - `cache_key = hash(L5_hash + L2.6_hash + L2.7_hash)`.
  - Recompute immediately if any upstream artifact hash mismatch is detected.
- **Maintenance**:
  - Must be deletable anytime.
  - Must NOT have sidecars.
  - Must NOT enter the governance registry.
