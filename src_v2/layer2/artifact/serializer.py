"""
ARTIFACT: Serializer Module

Responsibilities per L2_BOUNDARY_SPEC_v1.0:
- Delegate generic serialization, naming, and metadata formatting
  to ARTIFACT_CONTRACTS_v3.0.

Constraints:
- Must not recompute values
- Must not apply rounding transformations
- Must not inject dynamic fields
"""

import numpy as np

from src_v2.layer2.enforcement.exceptions import ConstitutionalViolation

def build_l2_artifact_payload(
    symbol: str,
    timestamps: np.ndarray,
    rs: np.ndarray,
    sidecar: dict
) -> dict:
    if type(symbol) is not str:
        raise ConstitutionalViolation("symbol must be strictly str.")

    if not isinstance(timestamps, np.ndarray) or not isinstance(rs, np.ndarray):
        raise ConstitutionalViolation("timestamps and rs must be numpy arrays.")

    if timestamps.dtype != np.int64:
        raise ConstitutionalViolation("timestamps dtype must be np.int64.")

    if rs.dtype != np.float64:
        raise ConstitutionalViolation("rs dtype must be np.float64.")

    if len(timestamps) != len(rs):
        raise ConstitutionalViolation("timestamps and rs must have identical length.")

    if len(rs) < 1:
        raise ConstitutionalViolation("rs length must be >= 1.")

    if np.isnan(rs).any():
        raise ConstitutionalViolation("rs must not contain NaN.")

    if np.isinf(rs).any():
        raise ConstitutionalViolation("rs must not contain Infinity.")

    if type(sidecar) is not dict:
        raise ConstitutionalViolation("sidecar must be strictly dict.")

    payload = {
        "symbol": symbol,
        "timestamps": timestamps.tolist(),
        "rs": rs.tolist(),
        "sidecar": sidecar
    }

    return payload
