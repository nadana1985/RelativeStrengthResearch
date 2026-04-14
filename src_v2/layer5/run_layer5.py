"""
LAYER-5 DEVELOPMENT RUNNER
Simplified runner for testing and local development.
"""
from src_v2.layer5.core.composite_engine import CompositeEngine
import pandas as pd

def run_dev():
    print("Layer-5 Development Runner")
    # Mock data for demonstration
    dates = ['2026-01-01', '2026-01-01']
    symbols = ['BTC', 'ETH']
    
    l2_7 = pd.DataFrame({
        'date': dates,
        'symbol': symbols,
        'quality_score': [80.0, 70.0]
    })
    
    l4b = pd.DataFrame({
        'date': dates,
        'symbol': symbols,
        'delta_t': [20.0, 10.0],
        'regime_phase': ['CONFIRMED', 'EARLY']
    })
    
    l2_6 = pd.DataFrame({
        'date': dates,
        'symbol': symbols,
        'structural_state': ['BULL_ACCELERATION', 'BULL_ACCELERATION'],
        'slope': [0.5, 0.4]
    })
    
    weights = {
        'w_quality': 0.4,
        'w_ctle': 0.35,
        'w_structural': 0.25
    }
    
    result = CompositeEngine.run(l2_7, l4b, l2_6, weights)
    print("Result Sample:")
    print(result)

if __name__ == "__main__":
    run_dev()
