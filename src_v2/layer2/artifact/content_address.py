"""
ARTIFACT: Content Address Module

Responsibilities per L2_BOUNDARY_SPEC_v1.0:
- Content-addressable SHA computation for emitted artifacts.
"""

import json
import hashlib

def compute_content_hash(payload: dict) -> tuple[str, str]:
    canonical_json = json.dumps(
        payload,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False
    )

    sha256_hex = hashlib.sha256(canonical_json.encode("utf-8")).hexdigest()

    return canonical_json, sha256_hex
