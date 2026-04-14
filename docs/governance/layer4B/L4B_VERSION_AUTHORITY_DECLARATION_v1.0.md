# L4B_VERSION_AUTHORITY_DECLARATION_v1.0

## AUTHORITATIVE CONTRACT DECLARATION
The document `L4B_CTLE_ARTIFACT_CONTRACT_v2.1` is hereby declared as the sole authoritative contract for Layer 4B (CTLE_L4B).

Explicitly stating: `L4B_CTLE_ARTIFACT_CONTRACT_v2.0` is superseded by `v2.1`.
No legacy alias exists in `v2.1`.

## EXPLICIT DEPRECATIONS
The following legacy documents are explicitly deprecated and hold no structural or governance authority:
* `L4B_SCHEMA_v1.0`
* `L4B_FORMAL_SURFACES_v1.0`
* `L4B_ARTIFACT_CONTRACT_v1.0`

## TERMINOLOGY & REFERENCE PROHIBITION
Any document referencing the following terms or aliases is invalid for production:
* `asset_id`
* `ctle_rank`
* `ctle_percentile` (legacy name)

## SCHEMA IDENTITY (BINDING)
The authorized and binding schema strictly mandates the following Column Order:
1. `date`
2. `symbol`
3. `ctle_score`
4. `ctle_percentile_rank`

No additional columns are permitted under any condition.
