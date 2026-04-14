# AUTOMATED DATA FREEZE GOVERNANCE SPECIFICATION

> [!IMPORTANT]
> **GOVERNANCE LEVEL: INSTITUTIONAL**
> This document defines the immutable architecture for Data Freeze Governance. It supersedes ad-hoc ingestion practices.

## 1. Institutional Architecture Diagram

The architecture decouples **Data Availability** (Exchange/Raw) from **Data Visibility** (Pipeline).

```mermaid
graph TD
    A[Exchange API] -->|Ingest (Daily)| B[Raw Data Lake (Append-Only)]
    B --> C{Freeze Governor}
    C -->|Discover| D[Latest Common Close]
    D -->|Compare| E[Current Version Limit]
    E -->|New Data Available > Delta| F[Proposal: Advance Version]
    
    subgraph "Governance Boundary"
        F --> G[Generate DATA_WINDOW_vX.md]
        G --> H[Logical Freeze Enforcement]
    end
    
    H -->|Input: Window End| I[Layer 1: Raw Data Loader]
    I -->|Trim > Window End| J[Validated Universe (vX)]
    J --> K[Pipeline Execution (L2-L5)]
    K --> L[Baseline Hash (vX)]
    L --> M[PRODUCTION_BASELINE_HASH_vX.md]
```

## 2. Phase 1: Automatic Discovery (Universe-Scoped)

The `Freeze Governor` executes the following algorithm to detect optimal freeze timestamps, strictly scoped to the **Validated Universe Snapshot**.

1.  **Load Universe Snapshot**: Load `universe_snapshot_vX.json` (Current Version).
    *   *Invariant*: Freeze Governor must operate on the **Validated Universe Snapshot (vX)** associated with the current DATA_WINDOW version. Universe changes must not retroactively alter prior window advancement decisions.
    *   *Constraint*: Ignore all raw files NOT present in this snapshot.
2.  **Extract Max Timestamp**: For each `Asset_i` in the Universe:
    *   Identify the `timestamp` of the *last complete daily candle* in `data/raw/{Asset_i}.json`.
    *   *Constraint*: Must be strictly `<= Exchange_Reported_Last_Closed_Candle`.
        *   (Where `Exchange_Reported_Last_Closed_Candle` is obtained deterministically from the exchange API. No system clock is used.)
3.  **Determine Common Watermark**:
    *   Calculate `Global_Max = min(Max_Timestamp(Asset_i))` for all `Asset_i` ∈ Universe.
    *   *Constraint*: If ANY universe asset lacks data continuity up to the candidate timestamp, the freeze **CANNOT** advance past that asset's limit.
    *   *Outcome*: Delisted or invalid assets (already excluded from Universe) do not block advancement.
4.  **Delta Check**:
    *   If `Candidate_Timestamp - Current_Freeze_Timestamp >= 86400000`:
    *   **Trigger Advancement Proposal**. (Explicit millisecond arithmetic: 86,400,000 ms).

## 3. Phase 2: Versioned Freeze Advancement

Upon approval of advancement, the system performs an **Atomic Version Increment**.

### Artifact: `DATA_WINDOW_v{Major}.{Minor}.json`
A JSON-strict definition of the freeze. Markdown is generated for human readability (`.md`), but JSON is the source of truth.

```json
{
  "version": "1.3",
  "previous_version": "1.2",
  "advancement_date": "2026-02-17T09:00:00Z",
  "freeze_timestamp_ms": 1771286399000,
  "freeze_date_iso": "2026-02-17T23:59:59Z",
  "universe_snapshot_version": "universe_v1.3.json",
  "universe_snapshot_hash": "a91bcf...",
  "universe_count": 235,
  "rationale": "Scheduled Daily Update"
}

### Universe Snapshot Pinning (Mandatory)
To ensure historical immutability, the **Freeze Governor** MUST load the specific universe snapshot referenced in the `DATA_WINDOW` artifact, NOT the current dynamic universe.
*   **Invariant**: Each `DATA_WINDOW_vX.json` must include a cryptographic hash and version reference of the `universe_snapshot_vX.json` used during freeze advancement.
*   **Constraint**: Universe changes require a NEW `DATA_WINDOW` version.
```

### Versioning Logic
- **Patch (x.x.1)**: Minor updates (metadata fixes, no data change).
- **Minor (x.1.x)**: Standard time advancement (Freeze moved forward).
- **Major (1.x.x)**: Constitutional Amendment or Schema Change.

## 4. Phase 3: Deterministic Rebuild Enforcement

Advancement implies a mandatory full rebuild. The `Governance Governor` orchestrates:

1.  **Set Environment**: Load `DATA_WINDOW_vX.json`.
2.  **Execute Pipeline**: Run Layers 1-5.
3.  **Verify**: Compute Layer 5 Hash.
4.  **Certify**: Write `PRODUCTION_BASELINE_HASH_v{Major}.{Minor}.md`.

### Artifact: `PRODUCTION_BASELINE_HASH_vX.md`
```markdown
# Production Baseline v1.3
- **Freeze Date**: 2026-02-17
- **Layer 5 Hash**: `dc5a52...`
- **Certified At**: 2026-02-18T00:15:00Z
```

## 5. Phase 4: Historical Reproducibility (Logical Freeze)

To satisfy **Requirement 6 ("Historical rebuilds must remain possible without exchange dependency")**, we implement **Logical Freeze Enforcement** at the Layer 1 Interface.

### The Problem
`data/raw` is mutable (append-only). If we ingest today, `BTC.json` changes. Re-running v1.2 (from Feb 5) on new data would violate determinism if it reads the new candles.

### The Solution: Read-Time Trimming
All Layer 1 Loaders (`load_candles`, `data_loader.py`) MUST accept a `governance_window` argument.

**Invariant Implementation**:
```python
def load_candles(filepath, freeze_ts=None):
    df = read_json(filepath)
    if freeze_ts:
        # HARD STOP: Discard all data after freeze_ts
        df = df[df.timestamp <= freeze_ts]
    return df
```

**Outcome**:
- Running `run_pipeline(version="1.2")` ingests `DATA_WINDOW_v1.2`, sets `freeze_ts=Feb 5`.
- Even if `raw` has Feb 20 data, the pipeline *sees* only Feb 5.
- **Determinism is mathematically guaranteed.**

## 6. Required Modifications

### New Files
1.  `src/governance/freeze_governor.py` (Discovery & Versioning Logic)
2.  `src/governance/window_loader.py` (Loads specific versions)

### Code Modifications
1.  **Layer 1 Loader (`src/layer2/computation.py`)**: Inject `freeze_ts` filter.
2.  **Pipeline Runners**: Accept `--version` arg, defaulting to `latest`.
3.  **Ingest**: Is strictly decoupled. Ingest fills the lake; Governance decides what to drink.

## 7. Risk Analysis

| Risk | Mitigation |
| :--- | :--- |
| **Partial Ingestion** | Governor checks `min(max_ts)` across universe. If one asset lags, Freeze does not advance. |
| **Date Mutation** | `DATA_WINDOW` files are hash-verified. |
| **Timezone Drift** | All timestamps strictly `UTC` and `ms` integer based. No `datetime` logic in core math. |

## 9. INSTITUTIONAL CLARIFICATIONS & FINAL CORRECTIONS

This section formalizes mandatory refinements to ensure absolute determinism, universe immutability, and automation integrity.

### 9.1 Freeze Advancement Authority
*   **Correction**: "Upon automatic validation of all governance invariants..." (replaces discretionary approval).
*   **Trigger**: Advancement occurs ONLY when:
    *   All pinned universe assets meet continuity requirements.
    *   `Global_Max` is strictly `>= Current_Freeze + 86,400,000 ms`.
    *   No intra-life gaps or partial ingestion detected.
    *   Universe snapshot is valid and hash-verifiable.
    *   No timestamp regression occurs.

### 9.2 Freeze Timestamp Source
*   **Invariant**: `Freeze Timestamp = Global_Max = min(Max_Timestamp(Asset_i))`
*   **Constraint**: It must NOT equal `Exchange_Reported_Last_Closed_Candle` or system clock. It always reflects the *slowest fully compliant asset* in the pinned universe snapshot.

### 9.3 Explicit Millisecond Arithmetic
*   **Invariant**: All time comparisons MUST use `Candidate_Timestamp - Current_Freeze_Timestamp >= 86400000`.
*   **Constraint**: No symbolic `+ 24h` operations. All timestamps must be UTC, Millisecond integer precision, and Timezone-agnostic.

### 9.4 Universe Snapshot Pinning (Mandatory)
*   **Invariant**: Freeze Governor MUST load the universe snapshot explicitly referenced in the current `DATA_WINDOW` artifact (`universe_snapshot_version`, `universe_snapshot_hash`).
*   **Constraint**: Freeze Governor MUST NOT load the dynamic universe. Universe changes require a NEW `DATA_WINDOW` version. No retroactive freeze recalculation allowed.

### 9.5 Logical Freeze Enforcement Hard Stop
*   **Invariant**: Layer 1 loaders MUST implement `df = df[df.timestamp <= freeze_ts]`.
*   **Outcome**: Guarantees historical rebuild reproducibility and raw lake immutability tolerance.

### 9.6 Exchange Clock Isolation
*   **Invariant**: NO part of the system (Governor, Pipeline, Version Manager) may use `datetime.now()`, `time.time()`, or system clock.
*   **Source**: Exchange time must be obtained via `Exchange_Reported_Last_Closed_Candle` (external & deterministic).

### 9.7 Atomic Version Increment Rule
*   **Process**:
    1.  Generate new `DATA_WINDOW_vX.json` & markdown.
    2.  Trigger full rebuild.
    3.  Generate `PRODUCTION_BASELINE_HASH_vX.md`.
    4.  Re-run rebuild for determinism validation.
    5.  **Commit**: Mark version ACTIVE only after successful hash match.
*   **Abort**: If hash mismatch occurs, version increment rolls back. No partial commits.

### 9.8 Universe Count Clarification
*   **Clarification**: `universe_count` is informational only.
*   **Authority**: Authoritative freeze binding is `Universe Snapshot Version` + `Hash`.

### 9.9 Partial Ingestion Guardrail
*   **Guardrail**: If ANY asset in the pinned universe has `Max_Timestamp(Asset_i) < Global_Max`, freeze advancement MUST abort.
*   **Constraint**: No auto-exclusion permitted during freeze advancement.

### 9.10 Determinism Proof Statement
Given a Version-pinned `DATA_WINDOW`, Version-pinned Universe Snapshot, Logical Freeze Trimming, Append-only raw lake, and No system clock usage, it follows that **Rebuilding DATA_WINDOW_vX at any future time T will produce identical Layer 5 hash.**
