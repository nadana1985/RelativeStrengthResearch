SYSTEM INTEGRITY SNAPSHOT LAYER
1. Purpose

Create a cryptographic attestation artifact that represents the entire system state at a point in time.

This is not a runtime check.

This is institutional memory.

2. Snapshot Identity Invariant

Define:

Snapshot must include:

Latest artifact SHA of each layer

Freeze prefix SHA (if active)

execution_registry hash

stage registry hash

environment fingerprint

constitution version

governance_state

audit_validated flag

3. Snapshot Artifact Format

Filename:

system_snapshot__{system_hash}.json

Sidecar required.

Snapshot must be:

Append-only

Immutable

Content-addressable

Time-stamped

Signed (optional future extension)

4. Snapshot Trigger Policy

Snapshot must be generated:

Before governance_state transition

After constitution version change

After environment baseline update

Before production activation

On scheduled interval (e.g., weekly)

5. Antigravity Development Constraints

Antigravity must:

Never auto-generate snapshot retroactively

Never mutate historical snapshot

Always recompute full SystemHash from live artifacts

Fail if any upstream artifact missing

No partial snapshots allowed.

6. Required Modules
src_v2/system_integrity/
    snapshot_builder.py
    snapshot_validator.py
    snapshot_registry.py

Snapshot builder must not depend on in-memory state.

It must read artifacts from disk.