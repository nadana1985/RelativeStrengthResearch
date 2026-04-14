import os
import json
from src_v2.system_integrity.universe_registry import UniverseRegistryLoader

class UniverseGuard:
    def __init__(self, registry_path="governance/universe_registry.json"):
        self.loader = UniverseRegistryLoader(registry_path)
    
    def emit_incident(self, incident_type, layer, target_timestamp, missing, extra, expected_size, actual_size):
        incident = {
            "incident_type": incident_type,
            "layer": layer,
            "timestamp": target_timestamp,
            "missing_symbols": sorted(list(missing)),
            "extra_symbols": sorted(list(extra)),
            "expected_universe_size": expected_size,
            "actual_universe_size": actual_size,
            "detected_at": target_timestamp
        }
        
        os.makedirs("governance/incidents", exist_ok=True)
        incident_file = f"governance/incidents/governance_incident_{incident_type}_{layer}_{target_timestamp.replace(':', '')}.json"
        with open(incident_file, 'w') as f:
            json.dump(incident, f, indent=2)
            
        print(f"CRITICAL: Governance incident emitted to {incident_file}")
        
    def validate_cross_layer_integrity(self, target_timestamp: str, layer_symbol_sets: dict):
        """
        Validates that U_L2(t) == U_L2.6(t) == U_L2.7(t) and matches the governed expected universe.
        layer_symbol_sets expects a dictionary like:
        {
            "L2": {"BTCUSDT", "ETHUSDT"},
            "L2.6": {"BTCUSDT", "ETHUSDT"},
            "L2.7": {"BTCUSDT", "ETHUSDT"}
        }
        """
        expected_u = self.loader.resolve_active_universe(target_timestamp)
        expected_size = len(expected_u)
        
        # 1. Compare each layer to the expected universe
        for layer, actual_u in layer_symbol_sets.items():
            if actual_u != expected_u:
                missing = expected_u - actual_u
                extra = actual_u - expected_u
                
                self.emit_incident(
                    incident_type="UniverseCollapse" if missing else "UnexpectedSymbols",
                    layer=layer,
                    target_timestamp=target_timestamp,
                    missing=missing,
                    extra=extra,
                    expected_size=expected_size,
                    actual_size=len(actual_u)
                )
                
                raise ValueError(f"Universe Invariant Violation in {layer} for {target_timestamp}. Missing: {missing}, Extra: {extra}")

        # 2. Strict Cross-Layer Equivalence
        u_l2 = layer_symbol_sets.get("L2", set())
        u_l26 = layer_symbol_sets.get("L2.6", set())
        u_l27 = layer_symbol_sets.get("L2.7", set())
        
        if not (u_l2 == u_l26 == u_l27):
            raise ValueError(f"Cross-layer invariant U2 == U26 == U27 violated. L2:{len(u_l2)} L2.6:{len(u_l26)} L2.7:{len(u_l27)}")
            
        return True
