# Layer 2.5 Acceptance Contract — BTC Environment Segmentation

Layer: 2.5  
Status: REQUIRED FOR RELEASE  
Blocking: YES

---

## Goal

Validate that Layer 2.5 correctly classifies
BTC market environments in a deterministic,
non-predictive, and window-bounded manner.

---

## A. Output Integrity

☐ Every window emits exactly one btc_environment_label  
☐ No missing labels  
☐ No null or empty values  

---

## B. Label Validity

☐ All labels belong to the allowed set:
   - BTC_FALLING
   - BTC_FLAT
   - BTC_CHOPPY
   - BTC_WEAK_UPTREND
   - BTC_STRONG_WITH_DOMINANCE

☐ No legacy fields (e.g., btc_direction) are used downstream  

---

## C. Determinism

☐ Identical inputs produce identical outputs  
☐ No randomness or adaptive behavior exists  

---

## D. Scope Enforcement

☐ Layer 2.5 uses BTC OHLCV data ONLY  
☐ No ALT behavior influences classification  
☐ No future data is accessed  

---

## E. Conceptual Correctness

☐ Flat + low volatility windows map to BTC_FLAT  
☐ Flat + high volatility windows map to BTC_CHOPPY  
☐ Sustained negative trends map to BTC_FALLING  
☐ Sustained positive trends map to BTC_WEAK_UPTREND or BTC_STRONG_WITH_DOMINANCE  

---

## F. Downstream Dependency

☐ Removing Layer 2.5 breaks Layer 3 execution  
☐ Layer 3 consumes ONLY btc_environment_label  

---

## Final Acceptance

Layer 2.5 is ACCEPTED only if
ALL checklist items above are satisfied.

Unchecked items block release.

---

Reviewer: ChatGPT  
Status: FINAL
