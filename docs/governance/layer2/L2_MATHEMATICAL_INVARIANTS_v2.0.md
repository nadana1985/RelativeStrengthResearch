# L2_MATHEMATICAL_INVARIANTS_v2.0.md

Status: Binding
Supersedes: v1.0
Layer: RS_OUTPUT_L2
Tier: 1 — System Critical
Governance Sensitivity: Constitutional

---------------------------------------------------------------------

0. PURPOSE

This document defines the complete mathematical invariant surface
for Layer 2 Relative Strength computation.

Serialization determinism is insufficient.

Layer 2 must guarantee:

- Numerical stability
- Temporal locality
- Property-based correctness
- Prefix immutability under freeze
- Cross-environment stability
- Cross-asset isolation
- Universe stability compatibility

Failure of any invariant = HARD STOP.

---------------------------------------------------------------------

1. FORMAL MATHEMATICAL DEFINITION

R_t = ALT_t / BTC_t

### PRIMARY STATE DEFINITION

R_t represents RELATIVE STRENGTH (RS) as a LEVEL.

RS is a STATE VARIABLE.

RS MUST NOT be transformed into:

* log returns
* differences
* normalized values

Any such transformation must be:

* declared as a separate derived metric
* MUST NOT replace R_t


All numeric values must be:

- float64
- IEEE 754 compliant
- No float32
- No implicit dtype casting
- No NaN
- No Infinity

---------------------------------------------------------------------

2. PROPERTY-BASED INVARIANTS (BITWISE STRICT)

2.1 Identity Invariant
If ALT_t == BTC_t ∀ t:

Then:
R_t == 1.0

Bitwise equality required.


--------------------------------------------------

2.2 Positive Relative Shock
ALT doubles, BTC constant:

RS doubles (R_t_final = 2 * R_t_initial)

Bitwise equality required.

--------------------------------------------------

2.3 Negative Relative Shock
BTC doubles, ALT constant:

RS halves (R_t_final = 0.5 * R_t_initial)

Bitwise equality required.

--------------------------------------------------

2.4 Scaling Invariance
Scale ALT and BTC by constant k:

R_t unchanged


--------------------------------------------------

2.5 Cumulative Log Identity
Σ r_t == ln(R_final / R_initial)

Bitwise equality required.

Detects:
- Accumulation drift
- Reduction order changes
- Parallel instability

---------------------------------------------------------------------

3. TEMPORAL INVARIANTS

3.1 Temporal Locality
R_t depends ONLY on:

ALT_t
BTC_t

No other rows permitted.


--------------------------------------------------

3.2 No Look-Ahead
Truncate dataset at T.

Recompute.

RS prefix ≤ T must be identical bitwise.

--------------------------------------------------

3.3 Prefix Freeze Invariant
Given freeze timestamp F:

If raw ≤ F unchanged
AND environment fingerprint unchanged
AND code identity unchanged

Then:
RS prefix ≤ F must be identical bitwise.

Otherwise:
Re-baselining required.

---------------------------------------------------------------------

4. ALIGNMENT INVARIANTS

4.1 Alignment Length
RS length must equal count of aligned timestamps
where both ALT and BTC exist.

Missing BTC ⇒ RS omitted.

4.2 Zero Division Guard
BTC_t must never equal 0.

If encountered:
validity_status = INVALID_ALIGNMENT_FAILURE
Abort asset computation.

---------------------------------------------------------------------

5. CROSS-ASSET ISOLATION INVARIANT

Each asset must be computed as:

RS(asset) = f(raw_asset, raw_BTC, freeze, environment)

No shared mutable state.
No global DataFrame.
No cross-asset rolling windows.
No cross-asset cache mutation.

Test:
Shuffle asset execution order.
Hashes must remain identical.

---------------------------------------------------------------------

6. UNIVERSE STABILITY PRE-CONDITION

For identical:

- Raw inputs
- Freeze timestamp
- Environment fingerprint
- Code identity

The set of assets with:

validity_status == VALID

must be identical.

Drift in VALID set = HARD STOP.

---------------------------------------------------------------------

7. NUMERIC ENVIRONMENT LOCK

The following are part of determinism scope:

- Python version
- NumPy version
- BLAS implementation
- OS version
- CPU architecture
- Container hash

Change in any above:

= Constitutional Numeric Event

Requires:

- Major schema version bump
- Full artifact re-baselining
- Archive previous artifacts
- Governance registry update

---------------------------------------------------------------------

8. RESOURCE DETERMINISM

Mandatory:

OMP_NUM_THREADS=1
MKL_NUM_THREADS=1

Parallel reduction prohibited.

Vectorization must not alter reduction order.

---------------------------------------------------------------------

9. CROSS-ENVIRONMENT VALIDATION

Mandatory test:

1. Compute 10-year RS on Machine A.
2. Compute identical on Machine B.
3. Compare SHA256.
4. Compare RS LEVEL values.
5. Compare prefix freeze region.

Bitwise equality required.


Mismatch = Release Blocked.

---------------------------------------------------------------------

10. REFACTORING RULE

The following changes require major version bump:

- Log implementation
- Float rounding precision
- Alignment rules
- Missing window handling
- Vectorization strategy
- Reduction order
- Numeric dependency version

Silent refactoring prohibited.

---------------------------------------------------------------------

11. LONG-TERM UPGRADE POLICY

When upgrading numeric environment:

1. Run full recomputation.
2. Compare artifacts.
3. If bitwise mismatch:
    - Bump major version.
    - Archive previous baseline.
    - Publish migration report.

Numeric upgrades are governance events.

---------------------------------------------------------------------

12. ENFORCEMENT

These invariants are programmatically testable.

Failure of any invariant:
- Abort layer
- Invalidate artifact
- Block CI
- Block production issuance

---------------------------------------------------------------------

---------------------------------------------------------------------

13. DOMAIN CONSISTENCY RULE

All downstream layers MUST operate on RS level (R_t).

Switching domain to:

* price (ALTUSDT)
* BTC
* returns

is PROHIBITED.

Violation → Constitutional failure.

---------------------------------------------------------------------

END OF L2_MATHEMATICAL_INVARIANTS_v2.0.md