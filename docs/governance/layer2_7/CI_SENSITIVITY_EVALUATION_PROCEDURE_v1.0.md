CI_SENSITIVITY_EVALUATION_PROCEDURE_v1.0

Scope: METRIC_OUTPUT_L2_7
Tier: Governance Enforcement (CI Layer)
Applies When: Governance State ≥ Transitional
Binding When: Governance State = Active

0. PURPOSE

This document defines the deterministic CI procedure for validating:

Layer 2.7 sensitivity bounds under controlled upstream perturbation.

This procedure ensures:

Path dependence is transparent

Drift is quantified

Thresholds are enforced

Silent instability is impossible

Version upgrades are governed

Failure of this procedure:

→ CI Block
→ Production artifact issuance prohibited

1. DEFINITIONS

Baseline Run
Execution of full pipeline under identical Determinism Scope without perturbation.

Perturbed Run
Execution of full pipeline after injecting controlled upstream structural mutation.

Perturbation Index (p)
Weekly index selected for structural modification.

Drift
Difference between baseline and perturbed metric outputs for t ≥ p.

Freeze Boundary (F)
Timestamp from Freeze Authority Registry.

2. PRECONDITIONS

Before CI sensitivity evaluation:

Determinism test must pass.

Freeze prefix test must pass.

Cross-asset isolation test must pass.

Schema validation must pass.

Environment fingerprint must match registry.

Sensitivity test never substitutes determinism test.

3. PERTURBATION MODEL

For Layer 2.7:

Perturbation Type:
SINGLE_BAR_STRUCTURAL_SHIFT

Definition:

At randomly selected non-freeze index p:

Modify structural_state[p]
OR

Modify swing flag at p
OR

Apply minimal displacement to structural displacement surface

Constraints:

p > freeze_index

p must not be first bar of dataset

p must not be inside freeze prefix

Perturbation magnitude must be minimal but valid

Perturbation must be deterministic:

np.random.seed(42)

Perturbation index selection must be reproducible.

4. BASELINE EXECUTION

Run full pipeline.

Store METRIC_OUTPUT_L2_7 artifact.

Capture:

SHA256

Metric arrays

Registry version

Environment fingerprint

Persist baseline in CI workspace only.

No production write allowed during sensitivity test.

5. PERTURBED EXECUTION

Apply perturbation to upstream structural artifact.

Re-run L2.7 only (no need to recompute L1/L2 if not involved).

Capture new METRIC_OUTPUT_L2_7 artifact.

Validate schema.

Validate determinism within perturbed scope.

6. DRIFT MEASUREMENT

For each metric m:

Let:

Baseline: m_base[t]
Perturbed: m_new[t]

Compute only for:

t ≥ p

Compute:

max_abs_drift_m = max(|m_new[t] - m_base[t]|)

Also compute:

mean_abs_drift_m
rms_drift_m

Primary enforcement metric:

MAX_ABSOLUTE_DEVIATION

7. FREEZE PREFIX ENFORCEMENT

For all t ≤ F:

Require:

m_new[t] == m_base[t]

Bitwise equality.

If any deviation detected:

→ Immediate Tier 1 Halt
→ Freeze violation

Sensitivity evaluation stops.

8. THRESHOLD ENFORCEMENT

Thresholds loaded from:

L2_7_SENSITIVITY_BOUND_REGISTRY_v1.0

For each metric m:

if max_abs_drift_m > threshold_m:
    violation = True

If ANY metric exceeds threshold:

→ CI Block
→ Require:
- Version increment
- Migration documentation
- Threshold re-declaration

No soft warning allowed in Active state.

9. CROSS-ASSET AGGREGATION RULE

For universe U:

For each asset:

Compute max_abs_drift_m_asset

Final metric drift:

max_drift_m_universe = max over assets

Worst-case asset governs.

No averaging across assets.

10. MULTI-PERTURBATION LOOP

Number of perturbations per CI run:

Declared in L2_7_SENSITIVITY_BOUND_REGISTRY_v1.0:

max_perturbations_per_test

Procedure:

For i in 1..K:
Select deterministic perturbation index
Execute evaluation
Track worst-case drift

Final drift per metric = max across perturbations.

11. ESCALATION POLICY

If threshold breached:

CI must:

Fail pipeline

Print:

Metric breached

Observed drift

Declared threshold

Perturbation index

Require:

metric_surface_version increment

registry_version increment

economic continuity declaration update

migration report

No override flag permitted in Active state.

12. LOGGING REQUIREMENTS

CI must record:

{
  "sensitivity_test_run_hash": "...",
  "baseline_sha": "...",
  "perturbed_sha": "...",
  "perturbation_indices": [...],
  "max_drift_per_metric": {...},
  "thresholds": {...},
  "freeze_prefix_status": "PASS/FAIL",
  "ci_result": "PASS/FAIL"
}

Log must be stored as CI artifact.

Not part of production namespace.

13. RESOURCE DETERMINISM

Sensitivity evaluation must:

Run under fixed thread count

Use same dependency lockfile

Use same container hash

Disable parallel reduction unless deterministic

Environment matrix testing may repeat sensitivity procedure across:

2 CPU profiles

2 thread profiles

All must produce identical drift measurements.

14. VERSION INTERACTION

If any of the following change:

Window size

Accumulator policy

Formula

Weight mapping

Scaling transform

Numeric dependency version

Then:

Sensitivity test must re-run
New thresholds must be declared
Registry version must increment

Silent formula change prohibited.

15. SANDBOX MODE

In sandbox:

Threshold breaches logged but do not block

Results marked experimental

execution_mode = sandbox

Sandbox cannot update Sensitivity Registry.

16. ACTIVE MODE ENFORCEMENT

When Governance State = Active:

Sensitivity CI:

Mandatory

Blocking

Non-optional

No manual override

No tolerance band

Failure blocks:

Production artifact issuance

L5 aggregation promotion

17. FAILURE SCENARIOS

Scenario A — Freeze Prefix Drift
Cause: Window crossing freeze
Result: Tier 1 Halt

Scenario B — Excessive Drift
Cause: Metric instability
Result: CI Block

Scenario C — Registry Mismatch
Cause: Registry version not updated
Result: CI Block

Scenario D — Non-deterministic perturbation
Cause: Unseeded randomness
Result: CI Block

18. FINAL ASSERTION

CI Sensitivity Evaluation guarantees:

Layer 2.7 remains economically interpretable

Structural amplification is measurable

Path dependence is transparent

Drift is governed

Upgrades are explicit

No silent metric mutation is possible

This procedure converts:

Mathematical declaration → Enforcement

Governance is not documentation.

It is executable discipline.