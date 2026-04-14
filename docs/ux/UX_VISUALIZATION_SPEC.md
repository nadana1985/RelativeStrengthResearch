# UX Visualization Specification

## Governance Rules

The UX layer is a read-only consumer of Layer-5 artifacts.

The UX must:

- Use QueryEngine as the ONLY data interface
- Never access artifact files directly
- Never recompute research metrics
- Never modify datasets
- Treat datasets as immutable

## Data Source

Layer-5 dataset schema:

symbol
date
quality_score
dominance_percentile
ctle_percentile_rank
structural_rank

## Visualizations

### 1. Cross Asset Dominance Heatmap

Purpose:
Reveal cross-asset leadership rotation.

Data:
dominance_percentile

X axis:
date

Y axis:
symbol

Color:
dominance_percentile (0-100)

### 2. Weekly Leaderboard

Bar chart showing top N assets for a selected date.

Data:
dominance_percentile

### 3. Asset Strength History

Time series for a selected asset.

Metrics:
quality_score
dominance_percentile
ctle_percentile_rank

## Module Structure

ui/
    app.py
    governed_loader.py
    query_engine.py

    visualizations/
        heatmap_rotation.py
        leaderboard.py
        asset_history.py

Libraries:
plotly
pandas
streamlit