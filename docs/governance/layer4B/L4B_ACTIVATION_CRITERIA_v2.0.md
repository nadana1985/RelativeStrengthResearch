# L4B_ACTIVATION_CRITERIA_v2.0

## 1. ACTIVATION CHECKLIST
The following criteria must be rigorously satisfied to activate Layer 4B:
* Determinism matrix across ≥2 CPU architectures validated
* Determinism across ≥2 thread profiles validated
* CrossSectionInputHash expanded validation completed
* Sensitivity bound registry validation active
* Sidecar metadata validation functional and strict
* Content-addressable naming enforcement verified
* Production namespace append-only enforcement confirmed
* Governance State embedded in metadata
* `audit_validated` flag present
* Constitution version embedded in sidecar

## 2. TRANSITIONAL STATE RESTRICTIONS
When Governance State = Transitional:
* No production issuance permitted
* `audit_validated` must be false
* Artifacts stored in sandbox namespace only

Binary activation rule applies.

## 3. GOVERNANCE REGISTRY UPDATE REQUIRED FOR L4B v2.0 ACTIVATION
To proceed with activation, the global Governance Registry must be patched:
* Stage Registry updated to reference `L4B_CTLE_ARTIFACT_CONTRACT_v2.0`
* DAG Definition hash updated
* Schema Authority Registry updated
* Sensitivity Bound Registry version embedded
* Execution Registry entrypoint hash recorded
* Constitution version embedded

Activation cannot proceed until the registry is formally updated.

## 4. L4B PRE-ACTIVATION CONSTITUTIONAL COMPLIANCE CHECKLIST
Prior to finalizing the Active state, confirm the following constitutional constraints:
- [ ] No v1 schema files remaining active
- [ ] No references to `ctle_rank` anywhere
- [ ] No references to `asset_id` anywhere
- [ ] Single authoritative schema definition
- [ ] Determinism matrix validated
- [ ] Freeze prefix SHA validated
- [ ] Sensitivity thresholds validated
- [ ] CrossSectionInputHash verified
- [ ] Sidecar validation automated
- [ ] Production namespace permission enforced
- [ ] CI governance gates active

Only if ALL true: Governance State may transition → Active.
