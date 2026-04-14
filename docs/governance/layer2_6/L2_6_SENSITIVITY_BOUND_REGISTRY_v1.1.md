# L2_6_SENSITIVITY_BOUND_REGISTRY_v1.1
Layer: STRUCTURAL_STATE_L2_6
Tier: 1 — System Critical
Resolution: Weekly
Governance Status: Binding

## 1. Perturbation Model (Layer A Base)

- **Allowed Perturbation Type**: Upstream L2 Relative Strength (RS) value mutation at a specific time index `i`.
- **Magnitude**: ±1 tick (±1e-8 for standard float64 normalized relative strength, or minimal definable float64 increment representing a strict lowest-order boundary shift).
- **Injection Method**: Single-bar shock. A singular RS value `R[i]` is perturbed to `R[i] ± magnitude` while keeping all `R[t \neq i]` unchanged, triggering a potential cascade in the recursive structural classification.

## 2. Measurement Metrics (Layer A Base)

- **Structural Flip Count ($F_{count}$)**: The total number of consecutive/downstream indices `t > i` where the mutated output structural state diverges from the baseline:
  $$F_{count} = \sum_{t=i+1}^{N} \mathbb{I}(S'_{t} \neq S_{t})$$
  *(Where $S'$ is the structural state sequence produced under perturbation, and $S$ is the original baseline state sequence).*
- **Structural Flip Ratio ($F_{ratio}$)**: The proportion of downstream elements structurally altered by the solitary antecedent perturbation:
  $$F_{ratio} = \frac{F_{count}}{N - i}$$

## 3. Evaluation Domain

- **Domain**: Strictly the **Freeze-Bound Prefix** (Rows universally conforming to `date <= freeze_timestamp_ms`).
- **Justification**: Path dependence requires a functionally deterministic and immutable foundation. Evaluating sensitivity across non-frozen data incorporates ongoing volatility that cannot be reliably pinned. The locked prefix guarantees any propagation trace belongs strictly to the injected perturbation.

## 4. Amplification Policy

- **Maximum Allowed $F_{ratio}$**: **1.0 (Uncapped)**
- **Doctrine of Cascade Acceptance**: Structurally, L2.6 is explicitly defined as an *amplifier* of upstream numeric truth. Imposing an upper limit on $F_{ratio}$ mathematically forces the system into utilizing arbitrary dampeners, multi-pass rolling horizons, or null buffering, all inherently defying strict Layer 2.6 invariants. Therefore, an infinite cascade in a strictly forward recursive regime is historically possible, legally permitted, and structurally valid. No continuous $F_{count}$ limit is mandated.

## 5. Catastrophic Drift Detection Layer (Layer B)

While true structurally-amplified cascades are legal, implementations prone to catastrophic index detachment or transition matrix corruption must be flagged. This layer targets anomaly signatures independent of $F_{ratio}$ magnitude.

**Catastrophic Drift Conditions:**

1. **Non-Pivot Global Cascade Validation**:
   - *Condition Check:* Suppose perturbation is injected at index `i` where baseline EventClass is `RANGE_BEHAVIOR` or `LOWER_HIGH_CONFIRMED`/`HIGHER_LOW_CONFIRMED` inside an `ACCUMULATION`/`DISTRIBUTION` anchor state. If $F_{ratio} \geq 0.95$ results from perturbing a bar that does *not* natively participate in a phase break, it flags extreme fragility.
   - *Rationale:* While major breaks can reshape downstream structure, minor intra-range noise should generally compress within the regime boundary. A 95%+ flip ratio originated off a pure neutral inside-bar denotes a likely loss of index bounds or a broken buffering matrix, not valid amplification.

2. **Phantom Phase Inversion**:
   - *Condition Check:* A transition directly transverses opposing macro states (e.g., $S \rightarrow ACCUMULATION$, $S' \rightarrow ACCELERATION_BEAR$ immediately) following perturbation, bypassing mandatory buffer regimes (`DECELERATION_BULL`/`DECELERATION_BEAR`).
   - *Rationale:* Violates totality and mapping rules established in `L2_6_TRANSITION_MATRIX_v1.0`. Any valid cascade MUST traverse the explicit table topology.

3. **Prefix Regime Erasure**:
   - *Condition Check:* Perturbation at index `i` retroactively alters calculated states for `t < i`.
   - *Rationale:* L2.6 is a strict forward-pass recursive state machine. Backward mutation forces an immediate halting violation of recursion rules.

## 6. Enforcement Classification

- **Layer A (High $F_{ratio}$ in Valid Cascade)**: **Advisory (CI Warning Only)**. Exists to satisfy Path Dependence Transparency System Invariants without obstructing legal model updates.
- **Layer B (Catastrophic Drift Detected)**: **Blocking (Tier 1 Halt / CI Hard Stop)**. These conditions strictly delineate mathematically invalid execution states, transition matrix mutilation, or index desynchronization. Pipeline must abort. This maintains absolute enforcement of path derivation validity without capping theoretical amplifier limits.

## 7. Version Binding

- **Registry Binding**: This threshold geometry, bounding theory, and metric equation definition is strictly locked to **L2_6_SENSITIVITY_BOUND_REGISTRY_v1.1** and legally governed under **L2_6_STRUCTURAL_ARCHITECTURE_v1.1** and **L2_6_TRANSITION_MATRIX_v1.0**.
- **Execution Binding**: CatastrophicDriftCondition definitions are structurally embedded as part of the formal registry hash, mandating that runtime enforcement logic match the registry entry exactly bit-for-bit to maintain environment authority.
- **Revision Control**: Any expansion/contraction of Catastrophic Drift Conditions, modification to measurement definitions, or alteration of enforcement levels fundamentally requires a formal registry version increment along with full baselining procedures per system governance.

---

SensitivityBound_L2_6_v1.1 preserves amplification,
detects catastrophic structural corruption,
and remains constitutionally aligned with
Path Dependence Transparency and L2 cascade acceptance.
