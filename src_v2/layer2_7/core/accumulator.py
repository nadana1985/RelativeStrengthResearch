"""
Layer 2.7 - Accumulator Policy Engine

Implements accumulator policies:
- REGIME_SCOPED
- CONTINUOUS

Strict constraints:
- No class-level mutable state
- No global registry
- Instance scoped per asset
- No cross-asset cache
- Explicit reset semantics
- Explicit initialization baseline declaration
- No implicit inheritance
"""
from typing import Dict, Any, Optional

class AccumulatorPolicy:
    """
    Base contract for all accumulators.
    Must be instantiated per-asset. No shared state.
    """
    def __init__(self, baseline_value: float = 0.0):
        # Strict instance-level scoping.
        self._state: Dict[str, Any] = {}
        self._baseline_value = float(baseline_value)
        self._current_value = self._baseline_value
        self._is_initialized = False

    def get_value(self) -> float:
        return self._current_value

    def reset_state(self) -> None:
        """Explicit reset semantics."""
        self._state.clear()
        self._current_value = self._baseline_value
        self._is_initialized = False

    def update(self, *args, **kwargs) -> float:
        raise NotImplementedError("Metrics must implement explicit update logic.")

    def declare_initialization_baseline(self) -> float:
        """Explicit baseline declaration requirement."""
        return self._baseline_value


class ContinuousAccumulator(AccumulatorPolicy):
    """
    CONTINUOUS Policy
    Persists across regime boundaries.
    """
    def reset_state(self) -> None:
        """Continuous accumulators generally do not reset during a run, but if forced, here is explicit."""
        super().reset_state()


class RegimeScopedAccumulator(AccumulatorPolicy):
    """
    REGIME_SCOPED Policy
    Must be explicitly reset on regime change.
    """
    def __init__(self, baseline_value: float = 0.0):
        # Explicit call to super - no implicit initialization
        super().__init__(baseline_value)
        self._current_regime: Optional[str] = None
        
    def process_regime_boundary(self, new_regime: str) -> bool:
        """
        Enforces explicit regime boundary reset.
        Returns True if a reset occurred.
        """
        if self._current_regime is None:
            self._current_regime = new_regime
            return False
            
        if self._current_regime != new_regime:
            self.reset_state()
            self._current_regime = new_regime
            return True
            
        return False
