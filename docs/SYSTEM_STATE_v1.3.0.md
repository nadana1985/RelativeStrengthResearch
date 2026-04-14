# SYSTEM_STATE_v1.3.0

**Status**: FROZEN / STABLE
**Last Updated**: 2026-02-19
**Canonical Hash**: `d8e87af264cb7d2e206778e5a6701a88c2da99211b4f4b5688153ed65530b222`

## Amendment Log
- **v1.3.0 (2026-02-19)**: Layer 5 Canonical Artifact Refactor. Engine-level renaming (`dominance_percentile`), strict schema enforcement, and ordered equality assertions.
- **v1.2.2 (2026-02-18)**: UX v1.4 Hardening.
- **v1.2.1 (2026-02-18)**: CTLE Scale Clarification.
- **v1.2 (2026-02-17)**: Layer 4B Audit Remediation.

------------------------------------------------------------
SECTION 2 — Canonical Layer Architecture
------------------------------------------------------------

### Layer 1: Canonical Raw Data
- **Official Name**: Raw Market Data Layer
- **Scope**: Ingestion and storage of external market data.
- **Responsibilities**: Fetching, cleaning, validating, and storage.
- **Allowed Inputs**: External Exchange APIs (Binance).
- **Guaranteed Outputs**: Raw OHLCV JSON files (`data/raw/*.json`).
- **Mathematical Ownership**: None (Passthrough).
- **Artifact Ownership**: `f:\RelativeStrengthResearch\data\raw\`

### Layer 2: Relative Strength Core
- **Official Name**: Alt-BTC Relative Strength Layer
- **Scope**: Computation of the base relative strength time series (ALT/BTC).
- **Responsibilities**: Log-return computation, normalization to BTC, ratio generation.
- **Allowed Inputs**: Layer 1 (ALT USD, BTC USD).
- **Guaranteed Outputs**: Normalized RS Time Series JSON (`data/derived/layer2/*_vs_BTC.json`).
- **Mathematical Ownership**: `ln(ALT/BTC)`
- **Artifact Ownership**: `src/layer2/`

### Layer 2.6: Structural State Overlay
- **Official Name**: Structural Regime Overlay
- **Scope**: Classification of market structure into discrete output states.
- **Responsibilities**: Fractal recognition, trend definition, state machine execution.
- **Allowed Inputs**: Layer 1 (BTC USD), Layer 2 (Derived Slope).
- **Guaranteed Outputs**: Structural State Time Series (`data/derived/layer2_6/*_structural_weekly.parquet`).
- **Mathematical Ownership**: 4-State Cycle Model (`ACCELERATION`, `DISTRIBUTION`, `RECOVERY`).
- **Artifact Ownership**: `src/layer2_6/`

### Layer 2.7: Metric Layer
- **Official Name**: Regime Quality Metrics
- **Scope**: Quantitative scoring of price behavior *conditional* on Layer 2.6 state.
- **Responsibilities**: Computing BADM, BDDM, BLE, BCE, Compression scores.
- **Allowed Inputs**: Layer 1, Layer 2.6 State.
- **Guaranteed Outputs**: Metric Tables (`data/derived/layer2_7/`).
- **Mathematical Ownership**: Impulse/Pullback mechanics.
- **Artifact Ownership**: `src/layer2_7/`

### Layer 4A: Classic Anti-Beta
- **Official Name**: Classic Anti-Beta Classification
- **Scope**: Correlation-based classification of asset behavior relative to BTC moves.
- **Responsibilities**: Computing Correlation ($\rho$), Relative Strength Signal, and Classifying (Amplifier, Rider, Anti-Beta).
- **Allowed Inputs**: Layer 1, Layer 2.
- **Guaranteed Outputs**: Classification JSONs (`data/derived/layer4/*.json`).
- **Mathematical Ownership**: $\rho(R_{ALT/BTC}, R_{BTC})$
- **Artifact Ownership**: `src/layer4.py`

### Layer 4B: CTLE
- **Official Name**: Counter-Trend Leg Expansion
- **Scope**: Identification of idiosyncratic expansion during BTC counter-trends.
- **Responsibilities**: Measuring divergence magnitude, duration, and dominance.
- **Allowed Inputs**: Layer 1, Layer 2.6 State.
- **Guaranteed Outputs**: CTLE Results Parquet (`data/derived/layer5_ctle/results.parquet`).
- **Mathematical Ownership**: Dominance Ratio, Peak Divergence.
- **Artifact Ownership**: `src/layer5/ctle_engine.py` (Note: Logically Layer 4B, physically hosted in `layer5` namespace).

### Layer 5: Composite Dominance Engine
- **Official Name**: Composite Dominance Engine
- **Scope**: Aggregation, weighting, and ranking of all upstream metrics.
- **Responsibilities**: Percentile ranking, regime-weighted scoring, structural ranking.
- **Allowed Inputs**: Layer 2.7, Layer 4B.
- **Guaranteed Outputs**: Final Dashboard Dataset (`data/derived/layer5/universe_dominance_weekly.parquet`).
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
| **CTLE Magnitude** | CTLE-Mag | L4B | `ctle_raw_magnitude` | Divergence * \|BTC_Ret\| | L5 | CORE |
| **CTLE Percentile** | CTLE-Pct | L4B | `ctle_percentile_rank` | Cross-Sectional Rank | L5 | CORE |
| **Dominance Ratio** | DomRatio | L4B | `dominance_ratio` | Days(Slope > 0) / Days(Total) | L5 | CORE |

### Layer 5 Entities
| Canonical Name | Abbreviation | Owning Layer | Output Column | Mathematical Owner | Consuming Layers | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Composite Dominance Percentile** | CDP | L5 | `dominance_percentile` | Weighted Sum Rank | UI | CORE |
| **Structural Rank** | SR | L5 | `structural_rank` | Global Rank | UI | CORE |

------------------------------------------------------------
SECTION 4 — Canonical Raw Data Constitution (Layer 1)
------------------------------------------------------------

- **Storage Location**: `data/raw/`
- **File Format**: JSON
- **Canonical Schema**: `timestamp`, `open`, `high`, `low`, `close`, `volume`.
- **Timezone**: UTC.
- **Invariants**: Monotonic, Zero Nulls, Continuous (Active Window).

------------------------------------------------------------
SECTION 5 — Artifact Production Authority Map
------------------------------------------------------------

| Artifact Name | Producer File | Owning Layer | Output Path | Format | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **L2.6 Structural State** | `src/layer2_6/run_layer2_6.py` | L2.6 | `data/derived/layer2_6/` | Parquet | CORE |
| **L2.7 Metrics** | `src/layer2_7/run_batch.py` | L2.7 | `data/derived/layer2_7/` | Parquet | CORE |
| **L4A Classifications** | `src/layer4.py` | L4A | `data/derived/layer4/` | JSON | CORE |
| **L4B CTLE Results** | `src/layer5/batch_ctle.py` | L4B | `data/derived/layer5_ctle/` | Parquet | CORE |
| **L5 Final Dataset** | `src/layer5/run_layer5_production.py` | L5 | `data/derived/layer5/` | Parquet | CORE |

------------------------------------------------------------
SECTION 6 — Artifact Schema Freeze (v1.3.0)
------------------------------------------------------------

### Layer 5 Canonical Schema (Ordered)
- **Exact Output Columns (Alphabetical)**:
    - `ctle_percentile_rank`
    - `ctle_raw_magnitude`
    - `dominance_percentile`
    - `pct_breakout_efficiency`
    - `pct_compression_score`
    - `pct_continuation_score`
    - `pct_ctle_raw_magnitude`
    - `pct_exhaustion_score`
    - `pct_strength_score`
    - `regime`
    - `structural_rank`
    - `universe_size`

- **Strictness**: STRICT LIST EQUALITY. Column order MUST match exactly.

------------------------------------------------------------
SECTION 9 — Determinism & Reproducibility Law
------------------------------------------------------------

- **Law**: Same Input + Same Code Version = **Identical Output**.
- **Hash Verification**: All layers MUST produce stable checksums.
- **Ordered Equality**: Production artifacts must guarantee deterministic column ordering.

------------------------------------------------------------
SECTION 11 — Validation & Integrity Policy
------------------------------------------------------------

- **Hard-Fail Rules**:
    - Schema violation (Missing columns, Extra columns, Wrong Order).
    - Nulls in mandatory fields.
    - Numeric Drift > 1e-9 (Strict Float Equality).

------------------------------------------------------------
SECTION 13 — Orchestration Authority
------------------------------------------------------------

- **Canonical Execution Order**:
    1. Ingestion (`src/layer2/computation.py`)
    2. Structural Logic (`src/layer2_6/run_layer2_6.py`)
    3. Production Metrics (`src/layer2_7/run_batch.py`) & anti-beta (`src/layer4.py`)
    4. CTLE (`src/layer5/batch_ctle.py`)
    5. Dashboard Assembly (`src/layer5/run_layer5_production.py`)

**Ratified: 2026-02-19**
**Status: ACTIVE**
**Version: 1.3.0**
