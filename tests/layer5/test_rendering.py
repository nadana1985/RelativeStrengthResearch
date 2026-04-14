import sys
import os
import pandas as pd
import plotly.graph_objects as go

# Project Root
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.append(PROJECT_ROOT)

from src.layer5.structural_data_loader import load_structural_data
from src.layer5.rendering.price_renderer import render_price
from src.layer5.rendering.regime_renderer import render_regime_background
from src.layer5.rendering.ctle_renderer import render_ctle
from src.layer5.rendering.rs_renderer import render_rs
from src.layer5.rendering.volume_renderer import render_volume
from src.layer5.rendering.execution_renderer import render_execution

def test_rendering_pipeline():
    print("1. Loading Data...")
    df = load_structural_data()
    print(f"Loaded {len(df)} rows.")
    
    # Pick an asset with data
    asset = "BTCUSDT"
    if asset not in df.index.get_level_values('symbol'):
        asset = df.index.get_level_values('symbol')[0]
    
    print(f"Testing Asset: {asset}")
    asset_df = df.xs(asset, level='symbol')
    
    # Slice 100 rows
    slice_df = asset_df.iloc[-100:]
    
    print("2. Testing Regime Renderer...")
    shapes = render_regime_background(slice_df)
    print(f"Generated {len(shapes)} regime shapes.")
    
    print("3. Testing Price Renderer...")
    trace_price = render_price(slice_df)
    assert isinstance(trace_price, go.Candlestick)
    print("Price Trace OK.")
    
    print("4. Testing RS Renderer...")
    trace_rs = render_rs(slice_df)
    assert isinstance(trace_rs, go.Scatter)
    print("RS Trace OK.")
    
    print("5. Testing Volume Renderer...")
    trace_vol = render_volume(slice_df)
    assert isinstance(trace_vol, go.Bar)
    print("Volume Trace OK.")
    
    print("6. Testing CTLE Renderer...")
    traces_ctle = render_ctle(slice_df)
    print(f"Generated {len(traces_ctle)} CTLE traces.")
    
    print("7. Testing Execution Renderer...")
    traces_exec = render_execution(slice_df)
    print(f"Generated {len(traces_exec)} Execution traces.")
    
    print("ALL RENDERERS PASSED.")

if __name__ == "__main__":
    test_rendering_pipeline()
