# Layer 2R — Acceptance Checklist

## Metric Integrity
- [x] Output is directionless
- [x] ALT-local normalization only
- [x] Uses closed historical data

## Window Discipline
- [x] Fixed BTC window
- [x] Fixed ALT response window
- [x] No adaptive logic

## Behavior Tests
- [x] Same BTC move → different ALTs → different magnitudes
- [x] Same ALT → larger move → larger magnitude
- [x] Flat BTC → no output

## UI Safety
- [x] No signal language
- [x] No color bias
- [x] No thresholds

## Final Verdict
- [x] Layer 2R is descriptive only
