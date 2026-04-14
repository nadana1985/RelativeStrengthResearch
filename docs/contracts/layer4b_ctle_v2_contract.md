# Layer 4B — CTLE v2 Implementation Contract

**Schema Version: L4B_SCHEMA_v2.0**
**Status: AUTHORITATIVE — Governance Remediation 2026-03-28**

---

## 1. Purpose
The Layer 4B Counter-Trend Leadership Expansion (CTLE v2) engine detects structural temporal offsets between Daily and Weekly timeframes. Its purpose is to quantify the "lead time" of relative strength transitions without resorting to price-based indicators or subjective scoring models.

## 2. Input Authority
Layer 4B derives its state strictly from:
- **L2 (RS Domain)**: Authoritative RS levels (ALT/BTC).
- **L2.6 (Structural State)**: Weekly and Daily transition events (HH/HL/LH/LL).
- **L2.7 (Quality Context)**: Used exclusively for environment validation, not for CTLE logic derivation.

## 3. Output Schema (Strict Order)
The engine MUST output exactly these 6 columns in the following order:
1. `date` (ISO-8601 String)
2. `symbol` (Asset Identifier)
3. `delta_t` (Float: Lead time in days, $t_{weekly} - t_{daily}$)
4. `regime_phase` (Enum: [EARLY, CONFIRMED, LATE, FAILED])
5. `event_timestamp` (Integer: Unix ms of the source Daily transition)
6. `event_age` (Float: Days since the source Daily transition)

## 4. Event Semantics Definition
- **$\Delta T$**: The number of days between the initial Daily structural transition and the subsequent Weekly master-clock confirmation.
- **EARLY**: Daily transition detected; Weekly confirmation pending.
- **CONFIRMED**: Both Daily and Weekly transitions achieved and aligned in direction.
- **LATE**: Weekly master-clock is strong but Daily has already diverged or reverted.
- **FAILED**: Daily transition occurred but reverted before Weekly confirmation was achieved.

## 5. Determinism Requirements
- All transition detection must be bitwise reproducible.
- Tie-breaking for simultaneous events must be handled by symbol name (Alphabetical ASC).
- Rounding for `delta_t` and `event_age` must use standard IEEE 754 precision.

## 6. Freeze Boundary Behavior
- Data strictly $\leq$ `freeze_timestamp` is immutable.
- No lookahead is permitted; transitions are detected only when the bar is closed in its respective resolution (Daily/Weekly).

## 7. Cross-Asset Isolation
- The detection of a transition in Asset A must have zero statistical or logical dependency on Asset B.
- No cross-sectional normalization (e.g., Z-scoring, Percentiles) is permitted within Layer 4B.

## 8. Failure Conditions
- **Missing L2.6 Anchor**: If an asset lacks a Weekly structural state, it cannot enter CTLE assessment.
- **Temporal Inversion**: If $t_{daily} > t_{weekly}$ (Weekly transition precedes Daily), the event is marked as a structural anomaly and filtered from L5 consumption.

## 9. Prohibitions
- ❌ NO `ctle_score` or price-divergence magnitude.
- ❌ NO `percentile_rank` within the CTLE engine.
- ❌ NO weighted sums or "momentum" adjustments.
- ❌ NO BTC-relative return calculations inside the engine logic.

---

**Authorized by: Antigravity AI (Governance Protocol)**
**Date: 2026-03-28**
