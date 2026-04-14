# Layer 2 Output JSON Schema — ALT vs BTC Relative Strength

Status: AUTHORITATIVE  
Applies to: data/derived/layer2/*.json  
Layer: 2 (ALT vs BTC only)

This schema defines the ONLY valid output structure for Layer 2.
Any deviation is a breaking violation.

---

## 1. File-Level Structure

Each asset MUST produce exactly one JSON file.

Example filename:
<ASSET>_vs_BTC.json  
(e.g., ETH_vs_BTC.json)

The file MUST contain a single JSON object.

---

## 2. Top-Level Fields (Required)

```json
{
  "layer": "layer2",
  "asset": "ETH",
  "reference_asset": "BTC",
  "timeframe": "1d",
  "window_definition": {...},
  "formula": {...},
  "series": [...],
  "integrity": {...}
}
No additional top-level fields are allowed.

3. Field Definitions
3.1 layer
"layer": "layer2"
Constant string

Used for downstream validation

3.2 asset
"asset": "ETH"
ALT symbol only

Must NOT include quote (no USDT)

3.3 reference_asset
"reference_asset": "BTC"
Constant value

BTC is mandatory

3.4 timeframe
"timeframe": "1d"
Must match input candle timeframe exactly

No aggregation allowed

3.5 window_definition
"window_definition": {
  "type": "fixed",
  "start": "2022-01-01T00:00:00Z",
  "end": "2025-12-31T00:00:00Z",
  "timezone": "UTC"
}
Rules:

Closed historical window

Identical definition across all assets

No rolling or adaptive windows

3.6 formula
"formula": {
  "name": "alt_btc_relative_ratio",
  "description": "ALT/USDT price divided by BTC/USDT price",
  "version": "v1.0",
  "inputs": ["ALTUSDT", "BTCUSDT"]
}
Rules:

Formula MUST be explicitly documented

Version bump required for any formula change

Description must be human-readable

4. series (Core Output)
"series": [
  {
    "timestamp": "2023-01-01T00:00:00Z",
    "relative_value": 0.07241
  }
]
Rules:

One entry per valid window timestamp

Timestamps MUST align exactly with input candles

Missing data → entry omitted (no nulls)

5. integrity Block (Mandatory)
"integrity": {
  "source_data": {
    "alt": "data/raw/ETHUSDT.json",
    "btc": "data/raw/BTCUSDT.json"
  },
  "deterministic": true,
  "checksum": "sha256:<computed_value>"
}
Rules:

Paths are informational (not for loading)

checksum must change if ANY input or formula changes

deterministic must always be true

6. Explicitly Forbidden Fields
The following MUST NOT appear anywhere in the file:

signal

label

rank

percentile

bullish / bearish

lead / lag

score

classification

cluster_id

Presence of any forbidden field = REJECT.

7. Semantic Guarantees
This schema guarantees:

No trading intent

No timing semantics

No cross-asset leakage

Safe consumption by Layer 2.5 and Layer 3

If a consumer infers strategy from this file,
the consumer is wrong — not the data.

8. Acceptance Rule
Layer 2 is NOT accepted until:

All assets produce schema-valid files

At least two independent runs match checksums

Schema is frozen and signed off

Until acceptance:

Layer 2.5 remains BLOCKED