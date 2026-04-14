# Layer 4 — CTLE Implementation Contract
File: layer4_ctle_implementation_contract.md
Version: L4B_SCHEMA_v2.0
Status: Implementation Authority (Phased Migration)
Depends On:
    - Layer 2.6 Daily Structural State
    - Layer 2.6 Weekly Structural State
    - [layer4b_ctle_v2_spec.md](file:///C:/Users/USER/.gemini/antigravity\brain/301d36db-c336-4788-b15a-9f2db69ed044/layer4b_ctle_v2_spec.md) (Frozen Spec)

---

# 1. Implementation Scope

This document defines the technical execution requirements for the **Cross-Timeframe Lead/Lag Engine (CTLE v2)**. It supersedes all legacy divergence-based logic.

No deviation from Version 2.0 Specification is permitted.

---

# 2. Required Inputs (RS-Only)

## 2.1 Daily Inputs (L2.6)
- Daily `structural_state` (HH/HL/LH/LL)
- Daily `timestamps`

## 2.2 Weekly Inputs (L2.6)
- Weekly `structural_state` (HH/HL/LH/LL)
- Weekly `timestamps`

## 2.3 Quality Filters (L2.7)
- `quality_score` (Optional post-filter)

---

# 3. Transition Mapping

## 3.1 Transition Detection
A transition event occurs at the bar where L2.6 confirms a flip from Bearish to Bullish (or vice-versa).
- **Bull Transition**: $[LH/LL] \rightarrow [HL/HH]$
- **Bear Transition**: $[HL/HH] \rightarrow [LH/LL]$

## 3.2 Timestamp Extraction
- `t_daily`: Timestamp of the Daily transition.
- `t_weekly`: Timestamp of the Weekly confirmation close.

---

# 4. Lead/Lag Computation

## 4.1 Delta Calculation ($\Delta T$)
$$ \Delta T = t_{weekly} - t_{daily} $$

## 4.2 Classification
- **LEADER**: $\Delta T > 0$
- **COINCIDENT**: $\Delta T = 0$
- **LAGGARD**: $\Delta T < 0$ (Structural anomaly)

---

# 5. Regime Phase Rules

Assign $Regime\_Phase$ per asset:
- **EARLY**: $t_{daily}$ is reached, $t_{weekly}$ is pending.
- **CONFIRMED**: Both $t_{daily}$ and $t_{weekly}$ achieved.
- **FAILED**: Daily flips, then reverts before Weekly confirms.
    - Logic: $t_{daily\_reverse} < t_{weekly}$

---

---

# 7. Determinism Requirement

Calculations must be bitwise deterministic across all execution environments. No lookahead is permitted beyond the bar currently being processed.

---

# 8. Prohibitions

- ❌ NO price-based divergence logic.
- ❌ NO absolute return calculation.
- ❌ NO BTC vs ALT return comparisons.
- ❌ NO rolling scorers or weighted sums.

---

# 9. Implementation Status

- **Logic**: Lead/Lag (Event-Driven)
- **Domain**: Relative Strength (RS)
- **Status**: Authorized for Phase 1 Migration
