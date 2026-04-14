# L2_6_SENSITIVITY_BOUND_REGISTRY_v1.0
Layer: STRUCTURAL_STATE_L2_6
Tier: 1 — System Critical
Resolution: Weekly
Governance Status: Binding

## 1. Perturbation Model

- **Allowed Perturbation Type**: Upstream L2 Relative Strength (RS) value mutation at a specific time index `i`.
- **Magnitude**: ±1 tick (±1e-8 for standard float64 normalized relative strength, or minimal definable float64 increment representing a strict lowest-order boundary shift).
- **Injection Method**: Single-bar shock. A singular RS value `R[i]` is perturbed to `R[i] ± magnitude` while keeping all `R[t \neq i]` unchanged, triggering a potential cascade in the recursive structural classification.

## 2. Measurement Metric

- **Structural Flip Count ($F_{count}$)**: The total number of consecutive/downstream indices `t > i` where the mutated output structural state diverges from the baseline:
  $$F_{count} = \sum_{t=i+1}^{N} \mathbb{I}(S'_{t} \neq S_{t})$$
  *(Where $S'$ is the structural state sequence produced under perturbation, and $S$ is the original baseline state sequence).*
- **Structural Flip Ratio ($F_{ratio}$)**: The proportion of downstream elements structurally altered by the solitary antecedent perturbation:
  $$F_{ratio} = \frac{F_{count}}{N - i}$$

## 3. Evaluation Domain

- **Domain**: Strictly the **Freeze-Bound Prefix** (Rows universally conforming to `date <= freeze_timestamp_ms`).
- **Justification**: Path dependence requires a functionally deterministic and immutable foundation. Evaluating sensitivity across non-frozen data incorporates ongoing volatility that cannot be reliably pinned. Using the frozen baseline explicitly demonstrates structural reality, verifying that given an identical deterministic past, precisely exactly how much future states hinge on microscopic upstream shifts.

## 4. Sensitivity Threshold

- **Maximum Allowed $F_{ratio}$**: **1.0 (100%)**
- **Philosophical Justification**: Structurally, L2.6 is explicitly defined as an *amplifier* of upstream numeric shifts. To mandate a finite bounding on structural propagation mathematically necessitates introducing dampening mechanisms (multi-bar smoothing matrices, hidden default states, hysteresis tolerances) which unequivocally violate the single-pass determinism requirements and the strict transition rules defined in `L2_6_STATE_MACHINE_INVARIANTS_v3.0`. Capping the ratio masks fundamental truths of path dependency. Thus, the threshold is defined as completely unbound (or 100% cascade potential), maintaining that infinite amplification inside a deterministic forward pass is the correct functional behavior, not a defect.

## 5. Enforcement Classification

- **Classification**: **Advisory (CI Warning Only)**.
- **Justification**: A severe structural cascade (e.g., $F_{ratio} = 0.90$) produced by an upstream ±1 tick alteration cannot be a CI failure state. If such a metric halted CI, it would structurally force engineering to break the non-masking constraint or buffer transition matrices just to satisfy a test suite. The $F_{count}$ and $F_{ratio}$ metrics exist strictly to fulfill the System Tier 1 standard of absolute visibility and mathematically document extreme sensitivities without obstructing authorized pipeline updates. 

## 6. Version Binding

- This threshold geometry, bounding theory, and metric equation definition is implicitly bound to the recursive structure initialized in **L2_6_TRANSITION_MATRIX_v1.0** and governed under **L2_6_STRUCTURAL_ARCHITECTURE_v1.1**.
- Any re-definition, alteration to the perturbation magnitude, or shift toward proactive 'masking/smoothing' thresholds constitutes an architectural break and fundamentally requires a formal registry version increment along with full baselining procedures.

---

SensitivityBound_L2_6_v1.0 is declared,
measurable, version-governed,
and constitutionally aligned with Path Dependence Transparency.
