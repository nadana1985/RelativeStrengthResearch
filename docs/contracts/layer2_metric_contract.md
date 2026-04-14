# Layer 2 Metric Contract — ALT vs BTC

## Definition
Layer 2 produces a relative strength representation of ALT against BTC.

Conceptually:
ALT/BTC behavior derived from ALT/USDT and BTC/USDT.

---

## Allowed Forms
Layer 2 may express relative strength as:
- Ratio curve
- Normalized relative index
- Log-relative curve

Exact formula choice is implementation-specific but must be documented.

---

## Windowing Rules
- Window-bounded
- Same timestamps for ALT and BTC
- Missing data must invalidate the window (no interpolation)

---

## Output Properties
Each output series must be:
- Deterministic
- Stateless
- Asset-local
- Comparable across assets

---

## Forbidden
- Directional labels (bullish/bearish)
- Threshold-based signals
- Ranking language (“best”, “top”)

---

## Layer 2 Extensions

Layer 2 may include formally specified sub-metrics.

Any Layer 2 sub-metric:
- MUST be explicitly documented
- MUST not introduce signals, timing, or decisions
- MUST inherit all Layer 2 invariants

Layer 2R (Relative Response Magnitude) is one such sub-metric
## Artifact Schema Definition

The canonical structure of Layer-2 artifacts MUST follow the schema below:

```json
{
  "symbol": "ALT_SYMBOL",
  "timestamps": [int],
  "rs": [float],
  "sidecar": { ... }
}
```

Rules:
- `timestamps`: MUST be UNIX epoch milliseconds.
- `timestamps`: MUST be strictly increasing.
- `rs`: MUST contain the relative strength values.
- Length of `timestamps` and `rs` MUST match EXACTLY.
- `timestamps` MUST align with the BTC reference window.
- Artifacts MUST be deterministic and asset-local.
- Sidecar content is governed by `GOVERNANCE_INTEGRITY_CONTRACT_v1.0`.

> [!NOTE]
> Backward Compatibility: Auditors SHOULD accept legacy artifacts using the `ts` field in place of `timestamps`, but all new artifacts MUST use `timestamps`.
