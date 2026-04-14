# Layer 5 — Final Ranking v2 Implementation Contract

**Schema Version: L5_SCHEMA_v2.0**
**Status: AUTHORITATIVE — Governance Remediation 2026-03-28**

---

## 1. Purpose
Layer 5 is the final ranking and prioritization engine. Its purpose is to perform a deterministic cross-sectional ordering of all available assets based on structural event priority, not score-based composites.

## 2. Input Authority (CTLE v2)
- **Primary Source**: Layer 4B (CTLE v2) artifact.
- **Secondary Sources**: Layer 2.6 (Structural state) and Layer 2.7 (Quality score) for contextual filtering.

## 3. Ranking Logic (Explicit, Ordered)
The engine MUST perform a multi-factor deterministic sort for each `date` cross-section using the following priority (Hierarchy of Sorting):

1. **Regime Phase Priority**:
   - Order: `EARLY` (Highest) > `CONFIRMED` > `LATE` > `FAILED` (Lowest).
2. **Delta_T ($\Delta T$)**:
   - Primary Tie-Break: **Lower $\Delta T$ is better** (Ascending Sort).
   - *Rationale*: Smaller temporal offsets indicate tighter, more coincident structural alignment.
3. **Event Age**:
   - Secondary Tie-Break: **More recent events preferred** (Lower `event_age`, Ascending Sort).
   - *Rationale*: New transitions carry higher information density than older, established regimes.
4. **Symbol**:
   - Final Deterministic Tie-Break: **Alphabetical** (Ascending Sort).

## 4. Determinism Requirements
- Output must be bitwise identical across all environments.
- Sorting must use a stable sort algorithm to preserve cross-sectional integrity.

## 5. Cross-Sectional Stability
- The rank of Asset A relative to Asset B must depend only on their own attributes as of $T$.
- No global normalization or percentile ranking is allowed across dates.

## 6. Freeze Behavior
- Ranks generated for dates $\leq$ `freeze_timestamp` are final and must not be recalculated unless the underlying L4B artifact is rebased.

## 7. Failure Handling
- **Missing CTLE Data**: If an asset lacks L4B fields (delta_t, regime_phase, etc.), it MUST be strictly excluded from the ranking pool.
- **No Synthetic Defaults**: No neutral fallbacks or "dummy" values are permitted.
- **Error Propagation**: Upstream data failure (L4B) must result in downstream absence (L5).
- **Quality Filter**: Assets with `quality_score < 0.5` (from L2.7) are strictly excluded from the ranking pool BEFORE sorting. This is a filtering rule, not a ranking input.

## 8. Schema Definition (Strict Order)
The engine MUST output exactly these 3 columns in the following order:
1. `date` (ISO-8601 String)
2. `symbol` (Asset Identifier)
3. `rank` (Integer Index, 1 = Highest Priority)

## 9. Prohibitions
- ❌ NO weighted scoring formulas ($Σ w_i \times S_i$).
- ❌ NO percentile ranking ($0-100$).
- ❌ NO cross-metric aggregation (e.g., averaging RS rank and Volatility rank).
- ❌ NO quality_score as a ranking input.
- ❌ NO lookahead bias during cross-sectional sorting.

---

**Authorized by: Antigravity AI (Governance Protocol)**
**Date: 2026-03-28**
