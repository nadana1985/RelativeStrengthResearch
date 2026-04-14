"""
ENFORCEMENT: Exceptions Module

Contains custom exceptions for Layer 2 bounds.

Responsibilities per L2_BOUNDARY_SPEC_v1.0:
- Define ConstitutionalViolation for invariant failures.
"""

class ConstitutionalViolation(Exception):
    pass
