# Layer 5 — Unified UX Contract (Terminal Visualization Layer)

**STATUS: ACTIVE — Constitutional Amendment 2026-02-18**

## 1. Purpose
The Layer 5 UX (Unified UX) serves exclusively as a **Terminal Visualization & Aggregation** layer. Its sole function is to render the authoritative state of the system as derived from upstream layers. It is strictly prohibited from generating new data, inferring states, or modifying the structural truth.

## 2. Data Inputs (Read-Only)
Layer 5 consumes the following frozen, read-only artifacts:
- **L2.6 Structural State** (Regime Classification)
- **L2.7 Metric Scores** (Relative Strength, Volatility, etc.)
- **L4A Anti-Beta Scores** (Correlation & Beta metrics)
- **L4B CTLE Scores** (Confluence Logic output)

All inputs must be treated as immutable. The UI must invoke these values directly without modification.

## 3. Dominance Composite Rule
The Dominance Percentile is a composite visualization metric, not a trading signal.

### Formula
$$
Dominance Percentile = \sum (w_i \times S_i)
$$
Where $S_i$ are normalized scores from upstream layers (L2.7, L4A, L4B) and $w_i$ are fixed, constitutionally defined weights.

### Normalization
- The final output **MUST** be normalized to a **0–100** scale.
- Any value outside this range indicates a calculation error and must be flagged.

### Prohibition
- **Creation of new mathematical signals within Layer 5 is strictly forbidden.** 
- No derived metrics may be introduced at the visualization layer.

## 4. No Prediction / No Advice Mandate
The interface must explicitly function as a retrospective analytical tool.

### Disclaimer Requirement
- A visible disclaimer must be present: *"This system provides structural analysis of historical data. It does not predict future price movements."*

### Language
- **No directional language** (e.g., "Buy", "Sell", "Target").
- **No probabilistic language** (e.g., "Likely to rise", "Probability of breakout").
- Use descriptive, structural terms (e.g., "Expansion", "Compression", "Aligned").

## 5. Auditability Clause
To ensure trust and system integrity:
- **Direct Mapping:** Every number displayed in the UI must map 1:1 to a value in an upstream layer or a simple arithmetic composite of them.
- **No Hidden Transformation:** Zero "black box" adjustments, smoothing, or heuristic tweaks are permitted in the UI code.
- **No Re-weighting:** The weighting logic defined in the contract must be hardcodable and visible. Dynamic re-weighting without a contract update is prohibited.

## 6. Terminal Rule
Layer 5 is the end of the data pipeline.
- **No Feedback Loops:** Data from Layer 5 must never be fed back into L2, L3, or L4.
- **No Downstream Consumption:** No other automated system may consume Layer 5 outputs for decision-making. Layer 5 exists solely for human observation.

## 7. CTLE Display Standard
To ensure consistent interpretation of the Layer 4B Counter-Trend Leadership Expansion metric:

- **Raw Magnitude (`ctle_raw_magnitude`)**: Must be labeled **"Raw Divergence Magnitude"**. This is an unbounded value (Relative Return × |BTC Return|) used for magnitude analysis.
- **Percentile Rank (`ctle_percentile_rank`)**: Must be labeled **"Divergence Rank (0-100)"**.
- **Behavioral Interpretation**: All context, tooltips, and structural classification MUST use the **Percentile** rank, not the Raw Score.

## 8. Provisional Data Disclosure Standard
To ensure trader cognition of signal latency and confirmation lag:

- **Definition**: The most recent 3 structural weeks of data (calculated from the global dataset maximum date) are classified as **Provisional**.
- **Visual Requirement**: All time-series charts must prominently distinguish this zone (e.g., via a light grey vertical background band).
- **Tooltip Requirement**: Hover data for points within this zone must explicitly state **"Status: Provisional"**.
- **Enforcement**: This disclosure is mandatory and cannot be disabled by user configuration.
