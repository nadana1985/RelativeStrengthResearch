from src_v2.system_integrity.universe_guard import UniverseGuard
from src_v2.system_integrity.lineage_guard import LineageGuard

class GovernanceController:
    def __init__(self, registry_path="governance/universe_registry.json"):
        self.universe_guard = UniverseGuard(registry_path)
        self.lineage_guard = LineageGuard()

    def validate_pre_execution(self, target_timestamp: str, required_upstream_artifacts: list, layer_symbol_sets: dict = None):
        """
        Top-level governance validation before permitting downstream execution.
        """
        from src_v2.system_integrity.code_hasher import compute_v2_code_hash
        current_code_hash = compute_v2_code_hash("src_v2")
        print(f"GOVERNANCE: Running pre-execution validations for {target_timestamp}...")
        
        # 1. Artifact Lineage Verification
        if required_upstream_artifacts:
            self.lineage_guard.validate_upstream_requirements(required_upstream_artifacts, target_timestamp, current_code_hash)
            print(f"GOVERNANCE: Lineage verified for {len(required_upstream_artifacts)} artifacts.")

        # 2. Cross-Layer Universe Integrity
        if layer_symbol_sets:
            self.universe_guard.validate_cross_layer_integrity(target_timestamp, layer_symbol_sets)
            print("GOVERNANCE: Universe invariants satisfied.")
            
        return True

# --- Example Integration Snippet ---
if __name__ == "__main__":
    controller = GovernanceController()
    
    # Mock data sets representing what pipeline orchestrator discovers
    mock_layer_symbols = {
        "L2": {"BTCUSDT", "ETHUSDT"},
        "L2.6": {"BTCUSDT", "ETHUSDT"},
        "L2.7": {"BTCUSDT", "ETHUSDT"}
    }
    
    # Empty mock list for files just to show logic structure
    mock_input_artifacts = []
    
    # Throws exception and aborts execution if violated
    try:
        controller.validate_pre_execution(
            target_timestamp="2025-02-15T00:00:00Z", 
            required_upstream_artifacts=mock_input_artifacts,
            layer_symbol_sets=mock_layer_symbols
        )
        print("Pipeline execution PERMITTED")
    except Exception as e:
        print(f"Pipeline execution ABORTED: {e}")
