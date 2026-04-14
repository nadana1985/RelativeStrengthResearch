# RelativeStrengthResearch — Failure Mode Playbook

## Governing Principle
Fail loudly. Never guess.

---

## Failure Classes
- FATAL → stop computation
- DEGRADED → compute + flag
- INFORMATIONAL → log only

---

## Binance Endpoint Resolution

### Endpoint List (Ordered)
1. https://api.binance.com
2. https://api1.binance.com
3. https://api2.binance.com
4. https://api3.binance.com

### Resolution Constraints
- **Transport-Layer Only**: Selection is purely for connectivity.
- **Deterministic**: Selection happens once per run.
- **Reusable**: The first working endpoint is used for the entire run.
- **No Semantic Impact**: Does not affect data values or metric outcomes.

---

## Ingest Failures

### Missing start/end candle
Class: FATAL  
Action: Asset INVALID

### Partial candle
Class: FATAL  
Action: Abort asset

---

## Transform Failures

### ALT/BTC missing
Class: DEGRADED  
Flag: SyntheticPairUsed

### Timestamp misalignment
Class: FATAL  
Action: Asset INVALID

### BTC ≤ 0
Class: FATAL  
Action: Abort immediately

---

## Analytics Failures

### Internal gaps
Class: DEGRADED  
Flag: DataGapDetected

### Consistency conflict
Class: DEGRADED  
Flag: ConsistencyWarning

---

## Forbidden Recovery
❌ Backfilling  
❌ Forward-filling  
❌ Window shrinking  

---

## Logging Requirement
{
  failure_code,
  failure_class,
  symbol,
  window_start,
  window_end,
  timeframe,
  reason
}
