# Layer 4 Forensic Inspection: Anti-Beta Correlation Analysis

## 1. EXECUTION AUTHORITY
- **True Authority**: `src/layer4_batch.py`
    - **Invoked By**: `contracts/audit/audit_runtime.py` (Key: "Layer4A").
    - **Status**: **PRODUCTION**.
- **Logic Kernel**: `src/layer4.py`
    - Contains `compute_layer4` function.
    - **Status**: **CORE**.
- **Dead / Drift / Split Brain Risk**: `src/layer4_batch_inception.py`
    - **Status**: **ORPHANED / DRIFT**.
    - **Evidence**: Not invoked by Audit. Not invoked by any pipeline script found.
    - **Risk**: Writes to the same output directory (`data/derived/layer4`). Potential to overwrite production artifacts with "Inception-Aligned" artifacts if executed manually.

## 2. INPUT / OUTPUT SURFACE
| Direction | Artifact | Format | Schema Version |
| :--- | :--- | :--- | :--- |
| **Input** | `data/raw/BTCUSDT.json` | Flat JSON (OHLCV) | V1 |
| **Input** | `data/raw/[ASSET]USDT.json` | Flat JSON (OHLCV) | V1 |
| **Input** | `data/derived/layer2/[ASSET]_vs_BTC.json` | JSON | **Hybrid** (Checks `rs_curve` first, then `series`) |
| **Output** | `data/derived/layer4/[ASSET].json` | Flat JSON | **Strict V2** (Audit Enforced) |

**Output Schema**:
- `relative_strength_score` (float)
- `correlation_rho` (float)
- `classification` (string: "BTC_AMPLIFIER", "BTC_RIDER", "ANTI_BTC", "WEAK", "N/A")

**Forbidden Keys** (Legacy):
- `metrics`
- `btc_regime`

## 3. MATHEMATICAL INVARIANTS
- **Correlation Form**: `ρ(LogReturns(ALT/BTC), LogReturns(BTC/USD))`
    - **Window**: Defined by `--start`, `--end`.
    - **Method**: Pearson Correlation (`statistics.correlation`).
    - **Assumption**: Aligning Daily Log Returns (t vs t).
- **Beta Logic**:
    - **Not Standard Beta**: Code does **not** calculate Covariance/Variance Beta.
    - **Anti-Beta Definition**: `ρ < 0` AND `S_anti > 0` (where `S_anti = R_ALT_BTC - |R_BTC|`).
- **Thresholds**:
    - **BTC Volatility**: `σ * sqrt(N)` (Total Volatility over Window).
    - **Classification**: Hardcoded logic in `layer4.py`.
- **Lookahead**:
    - **None**. `match_time_series` uses strict intersection of available data.
    - **Window Sensitivity**: High. Correlation is a window-dependent statistic. Changing T (start/end) changes ρ.

## 4. GOVERNANCE COMPLIANCE
- **Freeze Enforcement**:
    - **Mechanism**: **External**. `audit_runtime.py` passes the Freeze Date as `--end`.
    - **Code Compliance**: Passive. `layer4.py` logic `end_ms = iso_to_ms(window_end_iso)` respects the argument strictly.
- **Determinism**:
    - **Sorting**: `sorted(assets)` in Batch. `sorted(common_keys)` in Math.
    - **Floating Point**: Standard Python floats. No explicit rounding in calculation.
    - **Risk**: **Low**. Order is strictly enforced.

## 5. COUPLING ANALYSIS
- **Layer 2 Coupling**:
    - **Path**: Hardcoded `_vs_BTC.json` suffix.
    - **Schema**: Soft-Coupled (Backwards Compatible).
- **BTC Coupling**:
    - **Hardcoded**: `BTCUSDT.json` is required.
    - **Logic**: Entire classification depends on BTC Regime.
- **Upstream Dependencies**:
    - Implicit dependency on Layer 2 existing.

## 6. ARTIFACT CLASSIFICATION
- **Classification**: **DASHBOARD / INSPECTION ONLY**.
    - **Evidence**:
        - `contracts/Layer4_UI_Contract.md` defines it as "Factual Inspection Surface".
        - `src/layer5/run_layer5_production.py` does **NOT** load `data/derived/layer4`.
        - `src/layer5/pipeline/normalize_structural_layers.py` does **NOT** load `data/derived/layer4`.
- **Criticality**: **LOW** (Structural) / **MEDIUM** (UX/Insight).
- **Redundancy**: `window_[start]_[end].json` (Master File) is likely unused by any system process.

## 7. SCALABILITY PROFILE
- **Complexity**: **O(N * T)**.
    - **Sequential Processing**: `layer4_batch.py` processes assets one by one.
    - **I/O Bound**: Re-reads `BTCUSDT.json` (disk read + parse) for *every* asset.
    - **Memory**: Loads full history of BTC + ALT + L2 for every asset.
- **Bottleneck**:
    - At 10,000 assets, sequential I/O and redundant BTC parsing will follow linear degradation.
    - Currently acceptable for ~200 assets.

## 8. HISTORICAL ARTIFACT INTEGRITY
- **Repainting**:
    - **Input Sensitivity**: If `data/raw` or `data/derived/layer2` changes, L4 changes.
    - **Window Sensitivity**: **HIGH**. Correlation is a function of the specific window.
    - **Check**: Does it stabilize? Yes, for a fixed window [START, FREEZE], the output is deterministic.
- **Integrity**: **SAFE** (under Governance).

## 9. SEMANTIC VERSION DRIFT
- **Status**: **MANAGED DRIFT**.
- **Evidence**:
    - Code contains fallback logic for Legacy L2 Schema (`layer4.py`: `if 'rs_curve' in l2_json`).
    - Audit explicitly bans Legacy L4 Keys (`metrics`).
    - **Conclusion**: The layer is in transition but strictly gated by Audit.

## 10. TRUTH OWNERSHIP CONFLICT
- **Formula Authority**: `src/layer4.py` (Code).
    - **Conflict**: None. UI Contract describes behavior ("Correlation between..."), Code implements it.
- **Schema Authority**: `contracts/audit/audit_runtime.py`.
    - Audit enforces strict subset of keys.
- **Split Brain**: None active. `layer4_batch_inception.py` is dormant.

## FINAL VERDICT
**STRUCTURAL INTEGRITY**: **HIGH**.
**SCOPE**: **DASHBOARD ONLY**.
**RISK**: **LOW**.
