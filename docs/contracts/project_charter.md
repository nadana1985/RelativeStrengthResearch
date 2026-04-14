# RelativeStrengthResearch — Project Charter

## Purpose
Deterministically compute and report historical relative performance of altcoins versus BTC over explicitly defined time windows using Binance spot OHLCV data.

This project exists solely for comparative research.

---

## Scope

### In-Scope
- Ingest Binance spot OHLCV (closed candles only)
- Derive or ingest ALT/BTC price series
- Compute relative performance metrics
- Rank and filter assets by historical outperformance
- Produce research artifacts (tables, reports, dashboards)

---

## Explicit Non-Goals
❌ No signal generation  
❌ No trading logic  
❌ No optimization  
❌ No prediction or forecasting  
❌ No feedback into PatternAnalysis  
❌ No decision support framing  

---

## Pipeline (Authoritative)
1. Ingest
2. Transform
3. Analytics
4. Filter / Rank
5. Output

Order is fixed and non-negotiable.

---

## One Hard Rule
**This project produces facts, not decisions.**

If this rule is violated, the project is invalid.
