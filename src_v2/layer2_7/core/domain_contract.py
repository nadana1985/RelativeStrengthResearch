"""
DOMAIN CONTRACT — LAYER 2.7 (QUALITY METRICS)

INPUT DOMAIN REQUIREMENT:

All inputs MUST be derived from Relative Strength (RS):

```
RS_t = ALTUSDT_t / BTCUSDT_t
```

PROHIBITED INPUTS:

* raw ALTUSDT price
* BTC price independently
* return-only series without RS context

SEMANTIC DEFINITION:

Quality metrics evaluate:

```
stability, persistence, and strength of RS structure
```

NOT:

```
volatility or behavior of absolute price
```

DEPENDENCY RULE:

Layer 2.7 MUST consume:
- L2 RS output
- L2.6 structural state (RS-based)

Violation → INVALID METRIC OUTPUT
"""
