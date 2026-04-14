# L4B_ARTIFACT_CONTRACT_v1.0

## 1. CROSS-SECTION INPUT HASH
The artifact must contain a deterministic hash representing its input state:
```text
CrossSectionInputHash =
  hash(universe_snapshot,
       freeze_timestamp,
       metric_version,
       structural_version,
       canonical_time_index)
```
- Must embed in artifact metadata.
- Hash mismatch must block artifact issuance.

## 2. ARTIFACT CONSTRAINTS
- Deterministic row ordering.
- Stable serialization.
- Metadata includes:
    - `cross_section_input_hash`
    - `percentile_formula_version`
    - `tie_break_policy`
    - `registry_version`
