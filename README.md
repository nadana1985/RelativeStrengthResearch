# Relative Strength Research (RS Research)

### **Governed Relative Strength Pipeline for Crypto Research**

A strictly governed, deterministic data pipeline for quantitative analysis of Relative Strength (RS) between Altcoins and Bitcoin. Built for high-reliability research where auditability, bitwise reproducibility, and cryptographic state validation are non-negotiable.

## 🚀 Key Features
- **L0-G Governance**: Cryptographic execution guard ensuring every run matches the registered state.
- **Deterministic RS**: Bit-perfect calculation of RS ratios (ALT/BTC) across historical slices.
- **Structure Detection (L2.6)**: Algorithmic identification of Daily and Weekly structural regimes.
- **Quality Scoring (L2.7)**: Automated data contract enforcement and normalization metrics.
- **CTLE Lead/Lag (L4B)**: Cross-temporal anomaly detection for early-stage trend identification.
- **Ranking & Fusion (L5)**: Final multi-dimensional asset ranking and research models.

## 🏗️ Architecture Overview

The system operates as a Directed Acyclic Graph (DAG) of governed layers:
- **Layer 0-G**: The Governance Gatekeeper. Validates environment and state.
- **Layer 1**: Standardized Ingestion of raw market datasets.
- **Layer 2**: Core RS Ratio computation and series generation.
- **Layer 2.6**: Structural Transformation (Daily/Weekly overlays).
- **Layer 2.7**: Data Quality and Contract Enforcement.
- **Layer 4B**: CTLE (Cross-Temporal Lead/Lag) Engine.
- **Layer 5**: Final Ranking and Alpha Fusion.
- **Layer 6**: Read Model Service for the [Vite Dashboard](./ui).

## 🛠️ Quick Start

**Prerequisites:** Python 3.10+ and Node.js (for UI).

1.  **Clone and Setup**:
    ```bash
    git clone <repo-url>
    cd RelativeStrengthResearch
    python -m venv .venv
    source .venv/bin/activate  # On Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    ```

2.  **Execute Registered Pipeline**:
    ```bash
    python src_v2/run_pipeline_governed.py
    ```

## 🔄 Reconstruction
Existing data artifacts in `data/derived/` are never committed. To reconstruct the research state, ensure your `governance_registry.json` is healthy and run the pipeline; all identifiers and scores will be regenerated with 100% determinism.

> [!WARNING]
> **Data artifacts are regenerated via the pipeline — never commit large derived files (Parquet/JSON) to the repository.**

## ⚖️ License
Distributed under the **MIT License**. See `LICENSE` for more information.

**Author:** Nadana Sundaram

