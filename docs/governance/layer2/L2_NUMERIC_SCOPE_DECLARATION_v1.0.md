# L2_NUMERIC_SCOPE_DECLARATION_v1.0

Layer: RS_OUTPUT_L2  
Tier: 1 — Numeric Determinism Scope  
Status: Binding  
Supersedes: None  

---------------------------------------------------------------------

0. PURPOSE

This document defines the complete Determinism Scope for Layer 2.

Any change in declared scope constitutes
a Numeric Governance Event.

---------------------------------------------------------------------

1. NUMERIC ENVIRONMENT COMPONENTS

The following are part of Layer 2 Determinism Scope:

1.1 Python Version
Exact major.minor.patch version required.

1.2 NumPy Version
Exact version required.

1.3 BLAS Implementation
Declared and pinned.

1.4 Operating System Build
Major build identifier captured in environment fingerprint.

1.5 CPU Architecture
Must be recorded in fingerprint.

1.6 Container Hash
Docker image SHA256 must be embedded.

---------------------------------------------------------------------

2. THREAD POLICY

Layer 2 must enforce:

OMP_NUM_THREADS=1  
MKL_NUM_THREADS=1  

Parallel numeric reduction prohibited.

Any deviation invalidates determinism scope.

---------------------------------------------------------------------

3. FLOATING POINT POLICY

All numeric arrays must be:

- float64
- IEEE 754 compliant

Prohibited:

- float32
- implicit casting
- NaN
- Infinity

Explicit rounding policy must be declared in core.

Rounding may only occur if documented and versioned.

---------------------------------------------------------------------

4. LOG IMPLEMENTATION AUTHORITY

Natural log must be computed using:

numpy.log

Alternative log implementations require major version bump.

---------------------------------------------------------------------

5. CODE IDENTITY SURFACE

Code identity hash must include:

- src/layer2/core/*
- src/layer2/runtime/*
- src/layer2/enforcement/*
- src/layer2/artifact/*
- All configuration files affecting logic
- Dependency lockfile
- Execution entrypoint

Partial hashing prohibited.

---------------------------------------------------------------------

6. FREEZE GOVERNANCE COMPONENT

Freeze timestamp and registry hash are part of determinism scope.

Modification requires registry update.

---------------------------------------------------------------------

7. VERSION EVENT TRIGGERS

Major version bump required if:

- Numeric environment changes
- Log implementation changes
- Float precision changes
- Alignment rules change
- Freeze truncation rules change
- Validity logic changes

Minor version bump allowed only for documentation clarification
without runtime behavior change.

---------------------------------------------------------------------

8. CROSS-ENVIRONMENT VALIDATION REQUIREMENT

Layer 2 must pass:

- Dual-architecture SHA comparison
- Dual-OS SHA comparison
- Dual-thread SHA comparison

Artifact SHA mismatch blocks release.

---------------------------------------------------------------------

9. DECLARATION

Layer 2 numeric behavior is frozen by environment declaration.

Numeric upgrades are constitutional events.

END OF L2_NUMERIC_SCOPE_DECLARATION_v1.0