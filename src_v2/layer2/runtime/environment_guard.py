"""
RUNTIME: Environment Guard Module

Responsibilities per L2_BOUNDARY_SPEC_v1.0:
- Environment guard invocation.
- Ensures environment consistency before execution to limit version drift.
"""

import sys
import os
import numpy as np

from src_v2.layer2.enforcement.exceptions import ConstitutionalViolation

def validate_environment(
    required_python_version: str,
    required_numpy_version: str
) -> None:
    current_python_version = f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
    if current_python_version != required_python_version:
        raise ConstitutionalViolation(
            f"Python version mismatch. Expected: {required_python_version}, Got: {current_python_version}"
        )

    if np.__version__ != required_numpy_version:
        raise ConstitutionalViolation(
            f"NumPy version mismatch. Expected: {required_numpy_version}, Got: {np.__version__}"
        )

    omp_threads = os.environ.get("OMP_NUM_THREADS", "")
    if omp_threads != "1":
        raise ConstitutionalViolation(
            f"OMP_NUM_THREADS invariant failed. Expected: '1', Got: '{omp_threads}'"
        )

    mkl_threads = os.environ.get("MKL_NUM_THREADS", "")
    if mkl_threads != "1":
        raise ConstitutionalViolation(
            f"MKL_NUM_THREADS invariant failed. Expected: '1', Got: '{mkl_threads}'"
        )

    return None
