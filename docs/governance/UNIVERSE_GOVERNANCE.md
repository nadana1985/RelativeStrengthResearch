# Universe Governance Specification

## Purpose
Define the rules governing asset universe membership within the Relative Strength Research Pipeline to prevent cross-sectional instability and universe collapse across layers.

## Dynamic Universe Model
The universe may evolve over time due to listings and delistings. However, cross-layer consistency must be preserved at each timestamp. 

## Time-Indexed Universe Definition
Universe membership is time-indexed.
For timestamp `t`:
`U(t)` = set of active symbols at time `t`.

The universe may change across time but must remain identical across all computational layers for the same timestamp.

## Cross-Layer Universe Invariant
For any timestamp `t`:
`U_L2(t) == U_L2_6(t) == U_L2_7(t) == U_L4B(t)`

Layer 5 may operate on a subset only if governance rules explicitly filter symbols. Violation of this invariant invalidates cross-sectional ranking.

## Governance Registry Structure
Universe membership is governed by a registry artifact:
`governance/universe_registry.json`

## Universe Registry Artifact Format
The registry defines the listing boundaries of each asset.
```json
{
  "BTCUSDT": { "start_date": "2017-08-01", "end_date": null },
  "ETHUSDT": { "start_date": "2017-08-01", "end_date": null },
  "SOLUSDT": { "start_date": "2020-08-11", "end_date": null }
}
```

## Listing / Delisting Handling Rules
- `start_date` = listing date (asset becomes eligible for evaluation)
- `end_date` = delisting date or null (asset is removed from evaluation)
- Registry updates require formal governance approval and a system version bump.

## Replay Validator Universe Rules
The replay validator MUST determine the expected universe for any given timestamp using the `universe_registry.json`, NOT file system artifact discovery. This prevents silent universe collapse if files are missing.