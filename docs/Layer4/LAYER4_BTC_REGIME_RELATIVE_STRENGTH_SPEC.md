LAYER 4 — BTC REGIME-AWARE ALT RELATIVE STRENGTH (L4-RS)
Status

DESIGN LOCKED — NO CODE YET

Purpose (one sentence)

Layer-4 classifies and ranks ALT coins based on true strength relative to BTC, explicitly conditioned on BTC market regime.

Question This Layer Answers

“Which ALT coins are gaining or preserving value relative to BTC, and under what BTC regime?”

What This Layer Does NOT Do

❌ No prediction

❌ No buy/sell signals

❌ No indicators (RSI, MACD, EMA, etc.)

❌ No future candles

❌ No opinionated labels like “good / bad”

Inputs (STRICT)

Layer-4 does not ingest raw OHLCV.

It consumes already-derived Layer-2 / Layer-2R outputs only:

Required Inputs

BTC/USDT closed candles (from existing pipeline)

ALT/USDT closed candles

ALT/BTC closed candles

Explicit time window [T_start, T_end]

All inputs must already exist.

Core Mathematical Identity (Non-Negotiable)

This identity is assumed, not computed:

log_return(ALT/USDT) = log_return(BTC/USDT) + log_return(ALT/BTC)


Layer-4 relies on this identity for interpretation only.

Step 1 — BTC Regime Classification

BTC regime is determined only from BTC/USDT.

Computation
R_BTC = log(BTC_end / BTC_start)

Regime Labels
Regime	Condition
BTC_UP	R_BTC > +θ
BTC_FLAT	
BTC_DOWN	R_BTC < −θ

Where:

θ = volatility-normalized threshold (configurable, default = rolling σ)

Output
btc_regime: UP | FLAT | DOWN
btc_return: float

Step 2 — ALT Relative Strength Metrics

For each ALT:

R_ALT_BTC   = log((ALT/BTC)_end / (ALT/BTC)_start)
R_ALT_USDT = log(ALT_end / ALT_start)

Step 3 — Regime-Conditioned Strength Scores
A. BTC-Aligned Strength (BTC UP regime only)
S_align = R_ALT_BTC / abs(R_BTC)


Interpretation

S_align ≈ 0 → ALT merely followed BTC

S_align > 1 → ALT amplified BTC

S_align ≫ 1 → Capital-leading ALT

B. Anti-BTC Strength (BTC DOWN regime only)
S_anti = R_ALT_BTC − abs(R_BTC)


Interpretation

S_anti > 0 → ALT resisted BTC drawdown

S_anti ≫ 0 → Capital rotation / satoshi-style behavior

Step 4 — Correlation Validation (Mandatory Filter)

To avoid volatility artifacts:

ρ = correlation(ALT/BTC returns, BTC/USDT returns)

Rules

BTC-Aligned candidates: ρ > 0

Anti-BTC candidates: ρ < 0

Assets failing correlation rules are discarded.

Step 5 — Final ALT Classification

Each ALT is assigned exactly one class per window:

Class	Conditions
BTC_RIDER	BTC↑ and R_ALT_BTC ≈ 0
BTC_AMPLIFIER	BTC↑ and R_ALT_BTC ≫ 0
ANTI_BTC	BTC↓ and R_ALT_BTC > 0
WEAK	R_ALT_BTC < 0
Outputs (FACT-ONLY)
Per-Window Output Schema (JSON)
{
  "window": {
    "start": "YYYY-MM-DD",
    "end": "YYYY-MM-DD"
  },
  "btc": {
    "regime": "UP | FLAT | DOWN",
    "return": float
  },
  "assets": [
    {
      "symbol": "APT",
      "alt_btc_return": float,
      "alt_usdt_return": float,
      "score_align": float | null,
      "score_anti": float | null,
      "correlation": float,
      "classification": "BTC_AMPLIFIER | ANTI_BTC | BTC_RIDER | WEAK"
    }
  ]
}

Guarantees

Deterministic

Window-explicit

Regime-aware

Cross-pair consistent

Reproducible

Zero look-ahead bias

Why Layer-4 Exists (Boundary Declaration)

Layer-2 / 2R answers:

“How much did the ALT move?”

Layer-4 answers:

“Did the ALT gain value relative to BTC, and why?”

This insight cannot exist in earlier layers.

Minimal Output Summary (Mandatory)

BTC regime

Top BTC Amplifiers (if BTC_UP)

Top Anti-BTC assets (if BTC_DOWN)

Count of assets per class