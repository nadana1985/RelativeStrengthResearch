# Artifact Inspection Report
Version: v1.0
Generated: 2026-03-09
Status: COMPLETED (Post-Behavioral Analysis)

## 1. Artifact Directory Structure

The following directory structure was verified in the production environment:

- `data/raw_production/`: Input Layer 1 artifacts.
- `data/derived/layer2/`: Layer 2 (RS Curve) artifacts.
- `data/derived/layer2_6/`: Layer 2.6 (Structural State) artifacts.
- `data/derived/layer2_7/`: Layer 2.7 (Metrics/Quality) artifacts.
- `data/derived/layer5_ctle/`: **Layer 4B** (CTLE Panel) artifacts.
- `data/derived/layer5/`: Layer 5 (Final Ranking) artifacts.

## 2. Artifact Naming Patterns & Formats

| Layer | Naming Pattern | Format | Verified Examples |
| :--- | :--- | :--- | :--- |
| **LAYER1** | `{symbol}.json` | JSON | `1INCHUSDT.json`, `AAVEUSDT.json` |
| **LAYER2** | `rs_output__{hash}.json` | JSON | `rs_output__6e441130...json` |
| **LAYER2_6** | `structural_state__{hash}.json` | JSON | `structural_state__b8bc744c...json` |
| **LAYER2_7** | `metric_output__{hash}.json` | JSON | `metric_output__2ffcfb60...json` |
| **LAYER4B** | `results__{hash}.parquet` | Parquet | `results__62cd0f0f...parquet` |
| **LAYER5** | `final_ranking__{hash}.parquet` | Parquet | `final_ranking__0f32ba4d...parquet` |

## 3. Latest Active Artifacts (Governance Verified)

Resolved via `governance_registry.json` and SIAP Snapshot `93607bb9...`.

- **Layer 4B**: `results__62cd0f0fb3306448196722c8360abbff81f9894263d7bf6fc2ee7d6f012958b4.parquet`
- **Layer 5**: `final_ranking__0f32ba4d001ed6cfcd5e543cd6a9d3bdebbf8df9cec53b33aa893f60583020c8.parquet`

## 4. Documentation Alignment Applied

The following corrections were applied to `docs_v2/execution_map.md`:

1. **Path Correction**: Updated Layer 4B output directory from (implied) `layer4b` to `layer5_ctle`.
2. **Naming Schemas**: Added explicit `{prefix}__{hash}.{ext}` patterns for all derived layers.
3. **Format Alignment**: Confirmed and documented JSON format for L2.x and Parquet for L4B/L5.
4. **Registry Integration**: Added "Latest Active Artifacts" section to link documentation directly to the verified governance state.
5. **Consumption Mapping**: Verified that L2.6 and L2.7 consume `raw_production` directly, not via L2.
