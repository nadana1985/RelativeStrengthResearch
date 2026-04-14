LAYER 4 UI — TOOLTIP & HELP TEXT (VERBATIM)
1️⃣ Date Picker — Global Start

Label:
Global Start Date

Tooltip (verbatim):

Sets the earliest date you want to analyze.
For each asset, analysis will begin at the later of this date or the asset’s inception date.
Assets are never evaluated before they exist.

2️⃣ Date Picker — Global End

Label:
Global End Date

Tooltip (verbatim):

Sets the final date of analysis.
All metrics and classifications are computed using data up to this date only.
No future or forward-looking data is used.

3️⃣ Effective Window (Asset Table Column)

Label:
Effective Window

Tooltip (verbatim):

The actual date range used for this asset’s analysis.
Computed as:
max(Global Start, Asset Inception) → Global End
This ensures fair comparison without backfilling or missing history.

4️⃣ Mode Indicator

Label:
Mode: INCEPTION_ALIGNED

Tooltip (verbatim):

In inception-aligned mode, each asset is evaluated only over the period it actually existed.
Different assets may therefore have different analysis windows and BTC regimes.

5️⃣ BTC Regime Column

Label:
BTC Regime

Tooltip (verbatim):

BTC market condition over this asset’s effective window.

UP: BTC trended upward beyond volatility

DOWN: BTC trended downward beyond volatility

FLAT: BTC movement was statistically noisy
Relative conclusions are suppressed in FLAT regimes by design.

6️⃣ ALT/BTC Return Column

Label:
ALT/BTC Return

Tooltip (verbatim):

Logarithmic return of the asset relative to BTC over the effective window.
Positive values indicate outperformance vs BTC.
Negative values indicate underperformance vs BTC.
This is a historical fact, not a prediction.

7️⃣ Classification Column

Label:
Classification

Tooltip (verbatim):

Regime-conditioned classification based on historical behavior:

BTC_AMPLIFIER: Outperformed BTC during BTC_UP regime

BTC_RIDER: Moved with BTC without amplification

ANTI_BTC: Outperformed BTC during BTC_DOWN regime

WEAK: Underperformed BTC

FLAT: No classification due to BTC_FLAT regime

8️⃣ Correlation (ρ) Column

Label:
Correlation (ρ)

Tooltip (verbatim):

Correlation between ALT/BTC returns and BTC/USDT returns over the effective window.
Used only as a validation filter, not as a signal or score.

9️⃣ Min Window Days Filter

Label:
Min Window Days

Tooltip (verbatim):

Filters out assets whose effective analysis window is shorter than the selected duration.
This does not change calculations, only visibility.

🔟 Asset Inception Filter

Label:
Asset Inception Year

Tooltip (verbatim):

Filters assets based on their first available trading date.
This filter does not alter historical calculations.

1️⃣1️⃣ Classification Filter

Label:
Classification Filter

Tooltip (verbatim):

Filters assets by their historical classification.
No ranking or re-scoring is applied.

1️⃣2️⃣ Asset Detail — Price Chart Toggle

Label:
Show ALT/BTC Price Line

Tooltip (verbatim):

Displays the historical ALT/BTC price line over the effective window.
No indicators, overlays, or predictions are shown.

1️⃣3️⃣ Raw JSON Viewer

Label:
View Raw Layer-4 JSON

Tooltip (verbatim):

Displays the exact Layer-4 output used to populate this view.
This is the authoritative source of truth.

1️⃣4️⃣ Integrity Checksum

Label:
Integrity

Tooltip (verbatim):

Cryptographic checksum confirming deterministic and reproducible computation.
Identical inputs always produce identical outputs.

1️⃣5️⃣ Global Disclaimer (Footer)

Text (verbatim):

Layer-4 displays historical relative behavior versus BTC.
It does not provide predictions, signals, or investment advice.
BTC_FLAT regimes intentionally suppress relative conclusions.

FINAL UI CONTRACT STATEMENT (VERBATIM)

The Layer-4 UI is a factual inspection surface.
It may filter, group, and display results, but must never transform facts into recommendations or signals.