# L5_ARTIFACT_CONTRACT_v1.0

Artifact: FINAL_RANKING_L5
Tier: 1 — System Critical
Resolution: Weekly
Format: Parquet
Compression: Snappy

---

0. PURPOSE

The FINAL_RANKING_L5 artifact represents the final cross-asset dominance ranking produced by the system.

It aggregates metrics from:

* L2.7 (Regime Quality)
* L4B (CTLE Divergence)
* Structural ranking components

---

1. STORAGE

Location:

data/derived/layer5/

File:

universe_dominance_weekly.parquet

---

2. SCHEMA (BINDING)

Column Order (binding):

1. ctle_percentile_rank
2. date
3. dominance_percentile
4. quality_score
5. structural_rank
6. symbol

Rules:

* float64 precision required
* No null percentile values
* Deterministic column ordering
* Deterministic row ordering

Row Ordering:

date ascending
symbol ascending

---

3. ARTIFACT GOVERNANCE

Serialization must follow rules defined in ARTIFACT_CONTRACTS_v3.0.

Requirements:

* deterministic parquet writer
* fixed column order
* deterministic row ordering
* no nondeterministic metadata

---

4. LINEAGE REQUIREMENTS

Artifact metadata must include:

* upstream artifact hashes
* code identity hash
* freeze timestamp
* universe snapshot version
* weight configuration version

---

5. FAILURE CONDITIONS

Artifact is invalid if:

* column order changes
* null percentile values present
* deterministic ordering violated
* upstream artifact mismatch detected

Invalid artifact → audit rejection.

END OF L5_ARTIFACT_CONTRACT_v1.0
