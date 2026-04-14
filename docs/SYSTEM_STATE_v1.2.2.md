# SYSTEM_STATE_v1.2.2

**Status**: FROZEN (Partially) / FLUID (Layer 5)
**Last Updated**: 2026-02-18
**Canonical Hash**: [PENDING]

## Amendment Log
- **v1.2.2 (2026-02-18)**: UX v1.4 Hardening — Provisional Disclosure (T-3 Structural Weeks) and Semantic Clarification.
- **v1.2.1 (2026-02-18)**: CTLE Scale Clarification — Percentile-based behavioral classification formalized.
- **v1.2 (2026-02-17)**: Layer 4B Audit Remediation.
- **v1.1**: Initial Constitution.

------------------------------------------------------------
SECTION 2 — Canonical Layer Architecture
------------------------------------------------------------

### Layer 1: Canonical Raw Data
- **Official Name**: Raw Market Data Layer
- **Scope**: Ingestion and storage of external market data.
- **Responsibilities**: Fetching, cleaning, validating, and storage.
- **Forbidden Responsibilities**: Derivation, aggregation, normalization, ranking.
- **Allowed Inputs**: External Exchange APIs (Binance).
- **Guaranteed Outputs**: Raw OHLCV JSON files (`data/raw/*.json`).
- **Mathematical Ownership**: None (Passthrough).
- **Artifact Ownership**: `f:\RelativeStrengthResearch\data\raw\`

### Layer 2: Relative Strength Core
- **Official Name**: Alt-BTC Relative Strength Layer
- **Scope**: Computation of the base relative strength time series (ALT/BTC).
- **Responsibilities**: Log-return computation, normalization to BTC, ratio generation.
- **Forbidden Responsibilities**: Screening, ranking, regime modeling, signals.
- **Allowed Inputs**: Layer 1 (ALT USD, BTC USD).
- **Guaranteed Outputs**: Normalized RS Time Series JSON (`data/derived/layer2/*_vs_BTC.json`).
- **Mathematical Ownership**: `ln(ALT/BTC)`
- **Artifact Ownership**: `src/layer2/`

### Layer 2.5: Regime Quality (Defunct)
- **Status**: **DEPRECATED**.
- **Superseded By**: Layer 2.6 and Layer 2.7.
- **Artifact Ownership**: None.

### Layer 2.6: Structural State Overlay
- **Official Name**: Structural Regime Overlay
- **Scope**: Classification of market structure into discrete output states.
- **Responsibilities**: Fractal recognition, trend definition, state machine execution.
- **Forbidden Responsibilities**: Scoring, ranking, predictive modeling.
- **Allowed Inputs**: Layer 1 (BTC USD), Layer 2 (Derived Slope).
- **Guaranteed Outputs**: Structural State Time Series (`data/derived/layer2_6/*_structural_weekly.parquet`).
- **Mathematical Ownership**: 4-State Cycle Model (`ACCELERATION`, `DISTRIBUTION`, `RECOVERY`).
- **Artifact Ownership**: `src/layer2_6/`

### Layer 2.7: Metric Layer
- **Official Name**: Regime Quality Metrics
- **Scope**: Quantitative scoring of price behavior *conditional* on Layer 2.6 state.
- **Responsibilities**: Computing BADM, BDDM, BLE, BCE, Compression scores.
- **Forbidden Responsibilities**: Cross-sectional ranking, portfolio construction.
- **Allowed Inputs**: Layer 1, Layer 2.6 State.
- **Guaranteed Outputs**: Metric Tables (`data/derived/layer2_7/`).
- **Mathematical Ownership**: Impulse/Pullback mechanics.
- **Artifact Ownership**: `src/layer2_7/`

### Layer 4A: Classic Anti-Beta
- **Official Name**: Classic Anti-Beta Classification
- **Scope**: Correlation-based classification of asset behavior relative to BTC moves.
- **Responsibilities**: Computing Correlation ($\rho$), Relative Strength Signal, and Classifying (Amplifier, Rider, Anti-Beta).
- **Forbidden Responsibilities**: Regime-dependent scoring, multi-factor modeling.
- **Allowed Inputs**: Layer 1, Layer 2.
- **Guaranteed Outputs**: Classification JSONs (`data/derived/layer4/*.json`).
- **Mathematical Ownership**: $\rho(R_{ALT/BTC}, R_{BTC})$
- **Artifact Ownership**: `src/layer4.py`

### Layer 4B: CTLE
- **Official Name**: Counter-Trend Leg Expansion
- **Scope**: Identification of idiosyncratic expansion during BTC counter-trends.
- **Responsibilities**: Measuring divergence magnitude, duration, and dominance.
- **Forbidden Responsibilities**: General trend following, correlation analysis.
- **Allowed Inputs**: Layer 1, Layer 2.6 State.
- **Guaranteed Outputs**: CTLE Results Parquet (`data/derived/layer5_ctle/results.parquet`).
- **Mathematical Ownership**: Dominance Ratio, Peak Divergence.
- **Artifact Ownership**: `src/layer5/ctle_engine.py` (Note: Logically Layer 4B, physically hosted in `layer5` namespace).

### Layer 5: Composite Dominance Engine
- **Official Name**: Composite Dominance Engine
- **Scope**: Aggregation, weighting, and ranking of all upstream metrics.
- **Responsibilities**: Percentile ranking, regime-weighted scoring, structural ranking.
- **Forbidden Responsibilities**: New metric creation, data modification.
- **Allowed Inputs**: Layer 2.7, Layer 4B.
- **Guaranteed Outputs**: Final Dashboard Dataset (`data/derived/layer5/*.parquet`).
- **Mathematical Ownership**: Weighted Sum Model, Global Rank.
- **Artifact Ownership**: `src/layer5/dominance_engine.py`

------------------------------------------------------------
SECTION 3 — Canonical Model Ontology Registry
------------------------------------------------------------

### Layer 2.7 Entities
| Canonical Name | Abbreviation | Owning Layer | Output Column | Mathematical Owner | Consuming Layers | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Bull Acceleration Depth Model** | BADM | L2.7 | `strength_score` | Impulse/Retracement Ratio | L5 | CORE |
| **Bull Distribution Drift Model** | BDDM | L2.7 | `exhaustion_score` | High-Low Drift | L5 | CORE |
| **Breakout Liquidity Efficiency** | BLE | L2.7 | `breakout_efficiency` | Close/High Delta | L5 | CORE |
| **Bull Continuation Efficiency** | BCE | L2.7 | `continuation_score` | Continuation Prob. | L5 | CORE |
| **Compression Model** | Compression | L2.7 | `compression_score` | Volatility Contraction | L5 | CORE |

### Layer 4A Entities
| Canonical Name | Abbreviation | Owning Layer | Output Column | Mathematical Owner | Consuming Layers | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Anti-Beta Force** | AB-Force | L4A | `relative_strength_score` | RS Delta | UI | CORE |
| **Anti-Beta Classifier** | AB-Class | L4A | `classification` | Correlation Logic | UI | CORE |

### Layer 4B Entities
| Canonical Name | Abbreviation | Owning Layer | Output Column | Mathematical Owner | Consuming Layers | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **CTLE Score** | CTLE | L4B | `ctle_score` | Divergence * \|BTC_Ret\| | L5 | CORE |
| **Dominance Ratio** | DomRatio | L4B | `dominance_ratio` | Days(Slope > 0) / Days(Total) | L5 | CORE |

### Layer 5 Entities
| Canonical Name | Abbreviation | Owning Layer | Output Column | Mathematical Owner | Consuming Layers | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Composite Dominance Score** | CDS | L5 | `dominance_score` | Weighted Sum | UI | CORE |
| **Structural Rank** | SR | L5 | `structural_rank` | Global Rank | UI | CORE |

------------------------------------------------------------
SECTION 4 — Canonical Raw Data Constitution (Layer 1)
------------------------------------------------------------

- **Storage Location**: `data/raw/`
- **File Format**: JSON
- **Canonical Schema**:
    - `timestamp` (Integer, ms)
    - `open` (Float)
    - `high` (Float)
    - `low` (Float)
    - `close` (Float)
    - `volume` (Float)
- **Timezone Policy**: UTC (Implied from timestamp)
- **Invariants**:
    1. **Active Trading Window**: Defined as `[First Valid Candle, Last Valid Candle]`.
    2. **Active Continuity**: Daily data must be strictly continuous *within* the Active Trading Window. No gaps allowed.
    3. **Monotonic Timestamps**: Time must strictly increase.
    4. **Zero Nulls**: No `null` or `NaN` values allowed in OHLCV.
- **Validation Responsibility**: `src/layer2/computation.py` (Ingestion)

------------------------------------------------------------
SECTION 5 — Artifact Production Authority Map
------------------------------------------------------------

| Artifact Name | Producer File | Owning Layer | Output Path | Format | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **L2 RS Series** | `src/layer2/computation.py` | L2 | `data/derived/layer2/` | JSON | CORE |
| **L2R Series** | `src/layer2/computation.py` | L2R | `data/derived/layer2/` | JSON | DEPRECATED |
| **L2.6 Structural State** | `src/layer2_6/run_layer2_6.py` | L2.6 | `data/derived/layer2_6/` | Parquet | CORE |
| **L2.7 Metrics** | `src/layer2_7/run_batch.py` | L2.7 | `data/derived/layer2_7/` | Parquet | CORE |
| **L4A Classifications** | `src/layer4.py` | L4A | `data/derived/layer4/` | JSON | CORE |
| **L4B CTLE Results** | `src/layer5/batch_ctle.py` | L4B | `data/derived/layer5_ctle/` | Parquet | CORE |
| **L5 Final Dataset** | `src/layer5/run_layer5_production.py` | L5 | `data/derived/layer5/` | Parquet | CORE |

**Rule**: Single-producer rule is strictly enforced. No other scripts may write to these paths.

------------------------------------------------------------
SECTION 6 — Artifact Schema Freeze
------------------------------------------------------------

### Layer 2 Schema
- **Exact Output Columns**: `timestamp`, `relative_value`
- **Enum Columns**: None
- **Strictness**: SCHEMA DEFINED BY CONTRACT (`contracts/layer2_output_schema.md`)

### Layer 2.6 Schema
- **Exact Output Columns**: `date`, `open`, `high`, `low`, `close`, `volume`, `swing_high_flag`, `swing_low_flag`, `structural_state`, `reference_high`, `reference_low`, `weekly_slope`
- **Enum Columns**:
    - `structural_state`: [`BOOTSTRAP`, `BEAR_ACCELERATION`, `BEAR_RECOVERY`, `BULL_ACCELERATION`, `BULL_DISTRIBUTION`]
- **Strictness**: SCHEMA DEFINED BY IMPLEMENTATION

### Layer 4A Schema
- **Exact Output Columns**: `relative_strength_score`, `correlation_rho`, `classification`
- **Enum Columns**:
    - `classification`: [`BTC_AMPLIFIER`, `BTC_RIDER`, `WEAK`, `ANTI_BTC`, `N/A`]
- **Strictness**: SCHEMA DEFINED BY IMPLEMENTATION

### Layer 4B (CTLE) Schema
- **Exact Output Columns**: `segment_id`, `segment_state`, `segment_start`, `segment_end`, `segment_length`, `asset_symbol`, `btc_log_return`, `asset_log_return`, `relative_log_return`, `rs_slope`, `rs_acceleration`, `breakout_day`, `breakout_position`, `peak_divergence_day`, `peak_divergence_value`, `dominance_duration`, `dominance_ratio`, `ctle_score`, `ctle_percentile`, `ctle_level`
- **Enum Columns**:
    - `segment_state`: [`BEAR_ACCELERATION`, `BEAR_RECOVERY`] (Subset of L2.6)
- **Strictness**: SCHEMA DEFINED BY CONTRACT (`contracts/layer4_ctle_implementation_contract.md`)

### Layer 5 Schema
- **Exact Output Columns**:
    - `regime`
    - `dominance_score`
    - `structural_rank`
    - `universe_size`
    - `pct_strength_score`
    - `pct_exhaustion_score`
    - `pct_breakout_efficiency`
    - `pct_continuation_score`
    - `pct_compression_score`
    - `pct_counter_trend_pressure`
- **Enum Columns**:
    - `regime`: [`BEAR_ACCELERATION`, `BEAR_RECOVERY`, `BULL_ACCELERATION`, `BULL_DISTRIBUTION`]
- **Strictness**: SCHEMA DEFINED BY CONTRACT (`contracts/layer5_output_schema.md`)

------------------------------------------------------------
SECTION 7 — Data Lineage Constitution
------------------------------------------------------------

**Canonical DAG**:
1. `L1` → `L2`
2. `L2` → `L4A`
3. `L2` → `L2.6` (via Resampling)
4. `L2.6` → `L2.7`
5. `L2.6` → `L4B`
6. `L2.7` + `L4B` → `L5`

**Rules**:
- **No Circular Dependencies**: Downstream layers must simply consume upstream artifacts.
- **No Upstream Mutation**: Layers cannot modify data owned by previous layers.
- **No Bypass**: Layer 5 MUST NOT read Layer 1 directly for metrics (exception: price for display). It must consume scores from L2.7/L4B.

------------------------------------------------------------
SECTION 8 — Time & Resolution Policy
------------------------------------------------------------

- **Daily Definition**: Daily Close = 23:59:59 UTC (Binance Standard).
- **Weekly Aggregation Rule**: Monday 00:00:00 UTC to Sunday 23:59:59 UTC.
- **Fractal Depth**: 3-3 (3 candles left, 3 candles right) for Weekly Fractals.
- **Rolling Window Sizes**:
    - Layer 2.6 Slope: 5 Weeks.
    - Layer 4A Correlation: Dynamic (Segment Length) or Fixed (30D).
    - Layer 5 Dominance: 14 Days.
- **Ranking Method**: `min` (Pandas `rank(method='min')`).
- **Z-Score Window**: UNDEFINED (Not strictly enforced in L1-L5 core flow).

------------------------------------------------------------
SECTION 9 — Determinism & Reproducibility Law
------------------------------------------------------------

- **Law**: Same Input + Same Code Version = **Identical Output**.
- **Randomness**: Strictly forbidden. `random.seed` must be fixed if used, generally `random` should not be used.
- **Time-of-Execution Dependency**: Forbidden. `datetime.now()` is allowed ONLY for logging, never for logic.
- **Floating Point**: Determinism is required within standard float64 precision.
- **Hash Verification**: All layers MUST produce stable checksums.

------------------------------------------------------------
SECTION 10 — Cross-Sectional & Ranking Policy
------------------------------------------------------------

- **Universe Definition**: All USDT pairs in `data/raw` valid under Section 14.
- **Inclusion Criteria**:
    - Must have explicit continuous history in Active Trading Window.
    - Must not have Intra-Life gaps.
- **Percentile Ranking**:
    - Formula: $\frac{\text{rank} - 1}{N - 1} \times 100$
    - Range: $[0, 100]$
- **Weight Normalization**: Regime weights must sum to 1.0.
- **Score Clipping**: All final scores clipped to $[0, 100]$.

------------------------------------------------------------
SECTION 11 — Validation & Integrity Policy
------------------------------------------------------------

- **Missing Artifact Behavior**: Pipeline MUST FAIL hard. No partial pipelines.
- **Hard-Fail Rules**:
    - Schema violation.
    - Missing required columns.
    - Nulls in mandatory fields (e.g., `dominance_score`).
- **Checksum Enforcement**: Mandatory for Layer 5 outputs using `hash_utils.py`.
- **Validation Responsibility**: Each layer is responsible for validating its own inputs before processing.

------------------------------------------------------------
SECTION 12 — Deprecation & Evolution Protocol
------------------------------------------------------------

- **Layer 3 Status**: **DEPRECATED** / **FROZEN**. (Research State).
- **Layer 2R Status**: **DEPRECATED**. Replaced by L2.7.
- **Deprecation Enforcement**: Deprecated artifacts may remain on disk but MUST NOT be consumed by L5.
- **Schema Evolution**: Any change to specific output columns requires `SYSTEM_STATE_v1.3.md`.
- **No Silent Changes**: Logic changes without version bumps are strictly forbidden.

------------------------------------------------------------
SECTION 13 — Orchestration Authority
------------------------------------------------------------

- **Canonical Execution Order**:
    1. Ingestion (`src/layer2/computation.py`)
    2. Structural Logic (`src/layer2_6/run_layer2_6.py`)
    3. Production Metrics (`src/layer2_7/run_batch.py`) & anti-beta (`src/layer4.py`)
    4. CTLE (`src/layer5/batch_ctle.py`)
    5. Dashboard Assembly (`src/layer5/run_layer5_production.py`)
- **Entrypoint**: `src/run_pipeline.py` (or individual certified batch scripts).
- **Manual Skipping**: PROHIBITED in Production builds.
- **Failure Cascade**: A failure in any step halts the entire build.

------------------------------------------------------------
SECTION 14 — Constitutional Amendments (Gap Handling)
------------------------------------------------------------

- **Exception Clause**: "No Missing Candle" (Section 4) is amended to apply ONLY within the **Active Trading Window**.
- **Definitions**:
    - **Active Trading Window**: The time range between the asset's first valid daily candle and its last valid daily candle.
    - **Listing Start**: The timestamp of the first valid candle. If > Global System Start, this is a **Permitted Pre-Listing Gap**.
    - **Delisting End**: The timestamp of the last valid candle. If < Global System End, this is a **Permitted Post-Delisting Gap**.
- **Prohibitions**:
    - **Intra-Life Gaps**: Any missing daily candle strictly between Listing Start and Delisting End is severely FORBIDDEN.
    - **Outcome**: Assets with Intra-Life Gaps are **Constitutionally Invalid** and must be excluded from the Universe.
- **Algorithm**:
    - `discover_universe.py` must explicitly verify row-wise continuity ($TS_i - TS_{i-1} == 86400000$).
    - Assets failing this check are ejected.
    - No interpolation or forward-fill is permitted.

------------------------------------------------------------
SECTION 15 — Architectural Invariants
------------------------------------------------------------

1. **DAG Invariant**: Data always flows $L1 \to L5$. Never $L5 \to L2$.
2. **Layer Isolation**: Layer $N$ code should not import Layer $N+1$ code.
3. **Single Ownership**: One metric = One defining function. No duplicate implementations.
4. **UI Separation**: The UI (`src/ui/` or `src/layer5/dashboard/`) contains **NO** business logic. It only renders `data/derived/layer5/`.
5. **No Cross-Layer Placement**: L4 files stay in L4 directories (exception: L4B logical entity in L5 physical directory due to refactor, but logically distinct).
6. **Mathematical Non-Duplication**: Do not re-implement `rsi` or `slope` in 5 different places. Use shared utilities.

------------------------------------------------------------

**Ratified: 2026-02-17**
**Status: ACTIVE**
**Version: 1.2.1**
**Amendment 2026-02-18**: CTLE Scale Clarification — Percentile-based behavioral classification formalized.
