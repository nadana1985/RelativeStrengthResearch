# Canonical Documentation
Version: docs_v2.1
Generated: 2026-03-08

Sources:
- context/SYSTEM_MAP.md
- context/ARTIFACT_FLOW_MAP.md

# 01. SYSTEM OVERVIEW

The Relative Strength Research Pipeline is a deterministic, governance-heavy system designed for crypto-market research. It operates on a strict Layered Architecture where each layer provides auditable, bitwise-reproducible artifacts.

## System Intent

The system transforms raw exchange data into high-conviction ranking signals through a series of transformations:
1. **Ingestion**: Deterministic capture of OHLCV data.
2. **Analysis**: Relative Strength (RS) curve computation.
3. **Structural Classification**: Trend and swing state identification.
4. **Metric Aggregation**: Multi-dimensional scoring (Quality, Compression, Exhaustion).
5. **Cross-Sectional Ranking**: Final percentile-based leaderboards.

## Core Pillars

- **Determinism**: Identical inputs + Identical code = Identically hashed outputs.
- **Governance**: Every production artifact is gated by an audit run and a SIAP (System Integrity Attestation Protocol) snapshot.
- **Immutability**: Historical data behind the "Freeze Boundary" cannot be modified without a formal governance event.
- **Layered Visibility**: Artifacts are decoupled from logic, allowing visualization layers (Streamlit) to consume data without re-triggering computation.

## Operational Namespace

- `src_v2/`: Master execution logic.
- `data/raw_production/`: Tier 1 raw artifacts.
- `data/derived/`: Tier 2+ processed artifacts.
- `governance/`: Legal and technical anchors (Registry, Snapshots).
- `docs_v2/`: Canonical documentation (This Layer).
