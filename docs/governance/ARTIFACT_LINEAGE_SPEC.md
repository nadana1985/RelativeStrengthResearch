# Artifact Lineage Specification

## Purpose
To guarantee deterministic traceability, every derived artifact in the pipeline must enforce strict lineage metadata. This allows the system to trace any composite result back to its exact inputs, code version, and execution environment.

## Lineage Enforcement
Each artifact must be accompanied by a JSON sidecar file or embed the metadata within the JSON payload if it is a JSON artifact.

**Sidecar Naming Convention Formatting**:
Given an artifact `data/derived/layer5/final_ranking__<hash>.parquet`, the sidecar MUST be named `data/derived/layer5/final_ranking__<hash>.meta.json`.

## Required Metadata Schema
The following keys are strictly required for all pipeline artifacts:
- `symbol` (str): The asset identifier (e.g., "ETHUSDT"). Use "UNIVERSE" for cross-sectional ranking artifacts.
- `layer` (str): The pipeline layer (e.g., "LAYER5").
- `timestamp_utc` (str): ISO 8601 formatted execution timestamp.
- `code_identity_hash` (str): The SHA256 code identity hash of the execution environment or script.
- `upstream_dependency_hashes` (dict): A deterministic mapping of upstream dependency layer names to their respective artifact SHA256 hashes used as input.
- `row_count` (int): Number of time-series observations explicitly represented in the artifact.
- `schema_version` (str): The schema format version of the artifact structure.

## Verification Workflow
Before a layer acts on an upstream artifact, the execution guard must:
1. Validate the existence of the `.meta.json` sidecar.
2. Verify all required keys are present.
3. Validate that the runtime `code_identity_hash` is allowed.
4. Perform an integrity check matching the artifact hash against the sidecar footprint.
