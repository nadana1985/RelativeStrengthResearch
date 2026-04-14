# L5_COMPOSITE_ENGINE_SPEC_v1.0

Layer: FINAL_RANKING_L5

---

0. PURPOSE

Layer 5 aggregates upstream metrics into a cross-sectional dominance ranking.

Inputs:

* L2.7 quality_score
* L4B ctle_percentile_rank
* structural_rank

Output:

dominance_percentile

---

1. COMPOSITE FORMULATION

Final composite score is computed using weighted aggregation.

Score_final = Σ (w_i * metric_i)

Example:

Score = w1 * quality_score
+ w2 * ctle_percentile_rank
+ w3 * structural_rank

Weight sum must equal 1.0.

---

2. PERCENTILE RANKING

Ranking is cross-sectional.

For each asset:

P = count_below / N * 100

Where:

count_below = number of assets with lower composite score
N = total number of assets in the universe

---

3. CROSS-SECTIONAL DOMAIN

Layer 5 operates across assets.

All upstream layers operate per asset.

Therefore Layer 5 introduces:

* cross-asset comparison
* universe-dependent ranking

---

4. ECONOMIC INTERPRETATION

Dominance_percentile represents relative strength dominance across the universe.

Higher percentile implies stronger cross-asset dominance.

---

5. GOVERNANCE PRINCIPLE

Layer 5 must remain:

* deterministic
* freeze stable
* economically interpretable
* version governed

END OF L5_COMPOSITE_ENGINE_SPEC_v1.0
