# L6_CONTRACT_v1.0 — UX Read Model Data Contract

## 1. DATA SOURCES

| Source | Field | Final Mapping | status |
| :--- | :--- | :--- | :--- |
| **L5** | `rank` | `dominance_percentile` | Derived Approximation |
| **L2.7** | `quality_score` | `quality_score` | Artifact Match |
| **L2.6 Weekly** | `structural_states` | `structural_state` | Artifact Match |
| **Derived** | `Phase 9 Rules` | `event_age_days` | Derived Lifecycle |
| **Derived** | `Phase 9 Rules` | `strength_start_ts` | Derived Lifecycle |

---

## 2. OUTPUT FIELD DEFINITIONS

### 2.1 BASE ASSET FIELDS
- **symbol** (`string`): Asset ticker.
- **rank** (`int`): Canonical L5 rank (Required for UI clarity).
- **dominance_percentile** (`float`): `(1 - (rank / total_assets_per_date))`. 
  - *Note: Contextual per-date. Not cross-time comparable.*
- **quality_score** (`float`): Composite regime quality index [0, 1].
- **structural_state** (`string`): Categorical state (BULL, ACCELERATION, RANGE, etc.).

### 2.2 DERIVED LIFECYCLE FIELDS
- **strength_start_ts** (`int64`): Milliseconds since epoch.
- **event_age_days** (`int`): Days since `strength_start_ts`.
- **regime_phase** (`string`): EARLY (≤3d), MID (4-10d), LATE (>10d).

---

## 3. VIEW SCHEMAS

### 3.1 DAY VIEW (Snapshot)
```json
{
  "date": "YYYY-MM-DD",
  "assets": [
    {
      "symbol": "string",
      "rank": 0,
      "dominance_percentile": 0.0,
      "structural_state": "string",
      "quality_score": 0.0,
      "strength_start_ts": 0,
      "event_age_days": 0,
      "regime_phase": "string"
    }
  ]
}
```

### 3.2 MONTH VIEW (Calendar)
```json
{
  "month": "MM",
  "year": "YYYY",
  "days": [
    {
      "date": "YYYY-MM-DD",
      "leaders": [
        { "symbol": "string", "rank": 0, "dominance_percentile": 0.0 }
      ]
    }
  ]
}
```

### 3.3 YEAR VIEW (Aggregated)
```json
{
  "year": "YYYY",
  "months": [
    {
      "month": "MM",
      "mean_dominance": 0.0,
      "top_asset": "string"
    }
  ]
}
```
